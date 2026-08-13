"""
Website Opportunity Intelligence Engine - Main FastAPI Application
"""
import asyncio
import json
from datetime import datetime
from typing import List, Optional, AsyncGenerator
from contextlib import asynccontextmanager

from fastapi import FastAPI, HTTPException, Depends, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from fastapi.responses import StreamingResponse, FileResponse
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, func

from backend.config import settings
from backend.db.database import get_db, init_db, seed_blocklist
from backend.db.models import ScanRun, Lead, DirectoryBlocklist
from backend.api.schemas import (
    StartScanRequest, StopScanRequest, ConfigureAIRequest,
    ScanRunResponse, LeadSummary, LeadDetail, DashboardStats,
    SSELogMessage, BlocklistEntry, ExportOptions,
    HealthCheck, SystemStatus
)
from backend.discovery.search import BusinessDiscovery
from agents.skill_1_collector import Skill1EvidenceCollector
from agents.skill_2_and_3_analysts import Skill2RedesignAnalyst, Skill3CommercialQualifier
from backend.workers.scan_worker import worker_pool


# ============== Lifespan/Startup ==============

@asynccontextmanager
async def lifespan(app: FastAPI):
    """Application lifespan handler."""
    # Startup
    print(f"Starting {settings.APP_NAME} v{settings.APP_VERSION}")
    await init_db()
    
    # Seed blocklist
    async for db in get_db():
        await seed_blocklist(db)
        break
    
    print("Database initialized")
    print(f"Search provider: {settings.SEARCH_PROVIDER}")
    print(f"AI enabled: {settings.AI_ENABLED}, Provider: {settings.AI_PROVIDER}")
    
    yield
    
    # Shutdown
    print("Shutting down...")


# ============== App Creation ==============

app = FastAPI(
    title=settings.APP_NAME,
    version=settings.APP_VERSION,
    lifespan=lifespan,
)

# CORS for local development
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Mount static files
app.mount("/static", StaticFiles(directory="frontend"), name="static")


# ============== Helper Functions ==============

async def process_website(task) -> dict:
    """Process a single website through all skills."""
    from backend.db.database import async_session_maker
    from sqlalchemy.orm import sessionmaker
    
    url = task.url
    run_id = task.run_id
    
    async with async_session_maker() as db:
        # Create lead record
        lead = Lead(
            run_id=run_id,
            url=url,
            business_name=task.business_name,
            status="collecting",
        )
        db.add(lead)
        await db.commit()
        await db.refresh(lead)
        
        try:
            # Skill 1: Collect evidence
            collector = Skill1EvidenceCollector()
            evidence = await collector.collect(url, {
                "industry": task.industry or "",
                "location": task.location or "",
            })
            
            # Update lead with evidence
            lead.status = "analyzing"
            lead.navigation_data = evidence.get("navigation")
            lead.metadata = evidence.get("metadata")
            lead.dom_metrics = evidence.get("dom_metrics")
            lead.visual_data = evidence.get("visual_desktop")
            lead.responsive_data = evidence.get("responsive_data")
            lead.network_data = evidence.get("network_data")
            lead.technology_stack = evidence.get("technology_stack")
            lead.performance_metrics = evidence.get("performance_metrics")
            lead.accessibility_findings = evidence.get("accessibility_findings")
            lead.seo_data = evidence.get("seo_data")
            lead.content_freshness = evidence.get("content_freshness")
            lead.conversion_tasks = evidence.get("conversion_tasks")
            lead.screenshot_desktop = evidence.get("screenshot_desktop")
            lead.screenshot_mobile = evidence.get("screenshot_mobile")
            lead.status_code = evidence.get("status_code")
            lead.collected_at = datetime.utcnow()
            
            if "error" in evidence:
                lead.status = "failed"
                lead.error_message = evidence["error"]
                await db.commit()
                return {"id": lead.id, "status": "failed"}
            
            await db.commit()
            
            # Skills 2 & 3: AI Analysis (if enabled)
            if settings.AI_ENABLED:
                # Skill 2: Redesign analysis
                analyst = Skill2RedesignAnalyst()
                analysis_result = await analyst.analyze(evidence)
                
                lead.redesign_need_score = analysis_result.get("redesign_need_score")
                lead.sales_opportunity_score = analysis_result.get("sales_opportunity_score")
                lead.analysis_confidence = analysis_result.get("confidence")
                lead.critical_issues = analysis_result.get("critical_issues")
                lead.major_issues = analysis_result.get("major_issues")
                lead.moderate_issues = analysis_result.get("moderate_issues")
                lead.ignored_minor_issues = analysis_result.get("ignored_minor_issues")
                lead.recommended_scope = analysis_result.get("recommended_scope")
                lead.executive_summary = analysis_result.get("executive_summary")
                
                # Skill 3: Commercial qualification
                qualifier = Skill3CommercialQualifier()
                commercial_result = await qualifier.qualify(
                    evidence, 
                    task.industry or "", 
                    task.location or ""
                )
                
                lead.commercial_viability_score = commercial_result.get("commercial_viability_score")
                lead.estimated_project_tier = commercial_result.get("estimated_project_tier")
                lead.budget_signals = commercial_result.get("budget_signals")
                lead.pitch_angle = commercial_result.get("pitch_angle")
            
            lead.status = "analyzed"
            lead.analyzed_at = datetime.utcnow()
            await db.commit()
            
            return {
                "id": lead.id,
                "redesign_need_score": lead.redesign_need_score,
                "commercial_viability_score": lead.commercial_viability_score,
            }
            
        except Exception as e:
            lead.status = "failed"
            lead.error_message = str(e)
            await db.commit()
            
            return {"id": lead.id, "status": "failed", "error": str(e)}


async def sse_callback(run_id: int, event_type: str, data: dict):
    """Callback to broadcast SSE events."""
    # Store events in a way that SSE endpoint can access
    # For simplicity, we'll use a global dict (in production, use Redis)
    if not hasattr(app.state, 'sse_events'):
        app.state.sse_events = {}
    
    if run_id not in app.state.sse_events:
        app.state.sse_events[run_id] = []
    
    event = {
        "event_type": event_type,
        "run_id": run_id,
        "data": data,
        "timestamp": datetime.utcnow().isoformat(),
    }
    app.state.sse_events[run_id].append(event)


# ============== API Routes ==============

@app.get("/")
async def root():
    """Serve the frontend dashboard."""
    return FileResponse("frontend/index.html")


@app.get("/api/health", response_model=HealthCheck)
async def health_check():
    """Health check endpoint."""
    return HealthCheck(
        status="healthy",
        version=settings.APP_VERSION,
        database_connected=True,
        playwright_installed=True,
        ai_configured=bool(settings.OPENAI_API_KEY or settings.ANTHROPIC_API_KEY),
        search_provider_available=True,
    )


@app.get("/api/status", response_model=SystemStatus)
async def system_status():
    """Get system status and configuration."""
    return SystemStatus(
        app_name=settings.APP_NAME,
        version=settings.APP_VERSION,
        debug_mode=settings.DEBUG,
        search_provider=settings.SEARCH_PROVIDER,
        ai_enabled=settings.AI_ENABLED,
        ai_provider=settings.AI_PROVIDER if settings.AI_ENABLED else None,
        max_workers=settings.PLAYWRIGHT_MAX_WORKERS,
        database_path=settings.DATABASE_PATH,
        data_directory=settings.DATA_DIR,
    )


@app.post("/api/runs", response_model=ScanRunResponse)
async def start_scan(request: StartScanRequest, db: AsyncSession = Depends(get_db)):
    """Start a new website scan run."""
    
    # Create run record
    run = ScanRun(
        industry=request.industry,
        location=request.location,
        max_results=request.max_results,
        search_provider=request.search_provider,
        ai_enabled=request.ai_enabled,
        status="running",
    )
    db.add(run)
    await db.commit()
    await db.refresh(run)
    
    # Search for businesses
    discovery = BusinessDiscovery()
    results = await discovery.search(
        request.industry,
        request.location,
        request.max_results
    )
    
    if not results:
        run.status = "completed"
        run.error_message = "No results found"
        await db.commit()
        return ScanRunResponse(
            id=run.id,
            industry=run.industry,
            location=run.location,
            max_results=run.max_results,
            status="completed",
            search_provider=run.search_provider,
            ai_enabled=run.ai_enabled,
            created_at=run.created_at,
            leads_count=0,
        )
    
    # Start worker pool
    asyncio.create_task(
        worker_pool.start_run(
            run_id=run.id,
            urls=results,
            process_callback=process_website,
            sse_callback=lambda et, d: sse_callback(run.id, et, d)
        )
    )
    
    return ScanRunResponse(
        id=run.id,
        industry=run.industry,
        location=run.location,
        max_results=run.max_results,
        status="running",
        search_provider=run.search_provider,
        ai_enabled=run.ai_enabled,
        created_at=run.created_at,
        leads_count=len(results),
    )


@app.post("/api/runs/stop")
async def stop_scan(request: StopScanRequest, db: AsyncSession = Depends(get_db)):
    """Stop a running scan."""
    await worker_pool.stop_run(request.run_id)
    
    # Update run status
    result = await db.execute(
        select(ScanRun).where(ScanRun.id == request.run_id)
    )
    run = result.scalar_one_or_none()
    
    if run:
        run.status = "stopped"
        await db.commit()
    
    return {"status": "stopped", "run_id": request.run_id}


@app.get("/api/runs/{run_id}", response_model=ScanRunResponse)
async def get_run(run_id: int, db: AsyncSession = Depends(get_db)):
    """Get details of a specific run."""
    result = await db.execute(
        select(ScanRun).where(ScanRun.id == run_id)
    )
    run = result.scalar_one_or_none()
    
    if not run:
        raise HTTPException(status_code=404, detail="Run not found")
    
    # Count leads
    leads_count = await db.execute(
        select(func.count()).select_from(Lead).where(Lead.run_id == run_id)
    )
    
    return ScanRunResponse(
        id=run.id,
        industry=run.industry,
        location=run.location,
        max_results=run.max_results,
        status=run.status,
        search_provider=run.search_provider,
        ai_enabled=run.ai_enabled,
        created_at=run.created_at,
        updated_at=run.updated_at,
        completed_at=run.completed_at,
        leads_count=leads_count.scalar(),
    )


@app.get("/api/runs/{run_id}/leads", response_model=List[LeadSummary])
async def get_run_leads(run_id: int, db: AsyncSession = Depends(get_db)):
    """Get all leads for a run."""
    result = await db.execute(
        select(Lead).where(Lead.run_id == run_id).order_by(Lead.created_at)
    )
    leads = result.scalars().all()
    
    return [
        LeadSummary(
            id=lead.id,
            business_name=lead.business_name,
            url=lead.url,
            final_url=lead.final_url,
            status=lead.status,
            status_code=lead.status_code,
            redesign_need_score=lead.redesign_need_score,
            sales_opportunity_score=lead.sales_opportunity_score,
            commercial_viability_score=lead.commercial_viability_score,
            critical_issues_count=len(lead.critical_issues or []),
            major_issues_count=len(lead.major_issues or []),
            created_at=lead.created_at,
        )
        for lead in leads
    ]


@app.get("/api/leads/{lead_id}", response_model=LeadDetail)
async def get_lead(lead_id: int, db: AsyncSession = Depends(get_db)):
    """Get full details of a lead."""
    result = await db.execute(
        select(Lead).where(Lead.id == lead_id)
    )
    lead = result.scalar_one_or_none()
    
    if not lead:
        raise HTTPException(status_code=404, detail="Lead not found")
    
    return LeadDetail(
        id=lead.id,
        run_id=lead.run_id,
        business_name=lead.business_name,
        url=lead.url,
        final_url=lead.final_url,
        industry=lead.industry,
        location=lead.location,
        status=lead.status,
        status_code=lead.status_code,
        error_message=lead.error_message,
        navigation_data=lead.navigation_data,
        metadata=lead.metadata,
        dom_metrics=lead.dom_metrics,
        visual_data=lead.visual_data,
        responsive_data=lead.responsive_data,
        network_data=lead.network_data,
        technology_stack=lead.technology_stack,
        performance_metrics=lead.performance_metrics,
        accessibility_findings=lead.accessibility_findings,
        seo_data=lead.seo_data,
        content_freshness=lead.content_freshness,
        conversion_tasks=lead.conversion_tasks,
        screenshot_desktop=lead.screenshot_desktop,
        screenshot_mobile=lead.screenshot_mobile,
        redesign_need_score=lead.redesign_need_score,
        sales_opportunity_score=lead.sales_opportunity_score,
        analysis_confidence=lead.analysis_confidence,
        veto_triggered=lead.veto_triggered,
        critical_issues=lead.critical_issues,
        major_issues=lead.major_issues,
        moderate_issues=lead.moderate_issues,
        ignored_minor_issues=lead.ignored_minor_issues,
        recommended_scope=lead.recommended_scope,
        executive_summary=lead.executive_summary,
        commercial_viability_score=lead.commercial_viability_score,
        estimated_project_tier=lead.estimated_project_tier,
        budget_signals=lead.budget_signals,
        pitch_angle=lead.pitch_angle,
        created_at=lead.created_at,
        updated_at=lead.updated_at,
        collected_at=lead.collected_at,
        analyzed_at=lead.analyzed_at,
    )


@app.get("/api/dashboard/stats", response_model=DashboardStats)
async def get_dashboard_stats(db: AsyncSession = Depends(get_db)):
    """Get dashboard statistics."""
    
    # Total runs
    total_runs = await db.execute(
        select(func.count()).select_from(ScanRun)
    )
    
    # Active runs
    active_runs = await db.execute(
        select(func.count()).select_from(ScanRun).where(ScanRun.status == "running")
    )
    
    # Total leads
    total_leads = await db.execute(
        select(func.count()).select_from(Lead)
    )
    
    # High opportunity leads
    high_opps = await db.execute(
        select(func.count()).select_from(Lead).where(Lead.redesign_need_score >= 65)
    )
    
    # Average scores
    avg_redesign = await db.execute(
        select(func.avg(Lead.redesign_need_score)).where(Lead.redesign_need_score.isnot(None))
    )
    
    avg_commercial = await db.execute(
        select(func.avg(Lead.commercial_viability_score)).where(Lead.commercial_viability_score.isnot(None))
    )
    
    # Last run
    last_run = await db.execute(
        select(ScanRun).order_by(ScanRun.created_at.desc()).limit(1)
    )
    
    last_run_obj = last_run.scalar_one_or_none()
    
    return DashboardStats(
        total_runs=total_runs.scalar() or 0,
        active_runs=active_runs.scalar() or 0,
        total_leads=total_leads.scalar() or 0,
        high_opportunity_leads=high_opps.scalar() or 0,
        avg_redesign_score=avg_redesign.scalar(),
        avg_commercial_score=avg_commercial.scalar(),
        last_run_date=last_run_obj.created_at if last_run_obj else None,
    )


@app.get("/api/runs/{run_id}/sse")
async def sse_stream(run_id: int):
    """Server-Sent Events stream for real-time updates."""
    
    async def event_generator():
        last_event_index = 0
        
        while True:
            # Get new events
            if hasattr(app.state, 'sse_events') and run_id in app.state.sse_events:
                events = app.state.sse_events[run_id][last_event_index:]
                
                for event in events:
                    data = json.dumps(event)
                    yield f"data: {data}\n\n"
                
                last_event_index = len(app.state.sse_events[run_id])
            
            # Check if run is complete
            async for db in get_db():
                result = await db.execute(
                    select(ScanRun).where(ScanRun.id == run_id)
                )
                run = result.scalar_one_or_none()
                
                if run and run.status in ["completed", "stopped", "failed"]:
                    yield f"data: {json.dumps({'event_type': 'complete', 'status': run.status})}\n\n"
                    return
                
                break
            
            await asyncio.sleep(1)
    
    return StreamingResponse(
        event_generator(),
        media_type="text/event-stream",
        headers={
            "Cache-Control": "no-cache",
            "Connection": "keep-alive",
        }
    )


@app.get("/api/blocklist", response_model=List[BlocklistEntry])
async def get_blocklist(db: AsyncSession = Depends(get_db)):
    """Get directory blocklist."""
    result = await db.execute(
        select(DirectoryBlocklist).where(DirectoryBlocklist.is_active == True)
    )
    entries = result.scalars().all()
    
    return [
        BlocklistEntry(
            id=e.id,
            domain_pattern=e.domain_pattern,
            category=e.category,
            is_active=e.is_active,
            created_at=e.created_at,
        )
        for e in entries
    ]


# Run with uvicorn
if __name__ == "__main__":
    import uvicorn
    uvicorn.run(
        "main:app",
        host=settings.HOST,
        port=settings.PORT,
        reload=settings.DEBUG,
    )
