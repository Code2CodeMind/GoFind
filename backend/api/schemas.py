"""
Pydantic schemas for API request/response validation.
"""
from pydantic import BaseModel, Field, HttpUrl
from typing import Optional, List, Dict, Any, Literal
from datetime import datetime


# ============== Request Schemas ==============

class StartScanRequest(BaseModel):
    """Request to start a new website scan run."""
    industry: str = Field(..., description="Industry or business type (e.g., 'Dentists', 'Restaurants')")
    location: str = Field(..., description="Geographic area (e.g., 'Texas', 'Miami FL', 'New York City')")
    max_results: int = Field(default=50, ge=1, le=200, description="Maximum number of businesses to scan")
    search_provider: Literal["duckduckgo", "serper", "google_custom"] = Field(
        default="duckduckgo", 
        description="Search API provider to use"
    )
    ai_enabled: bool = Field(default=True, description="Enable AI analysis (Skills 2 & 3)")
    
    class Config:
        json_schema_extra = {
            "example": {
                "industry": "Dentists",
                "location": "Texas",
                "max_results": 50,
                "search_provider": "duckduckgo",
                "ai_enabled": True
            }
        }


class StopScanRequest(BaseModel):
    """Request to stop a running scan."""
    run_id: int


class ConfigureAIRequest(BaseModel):
    """Request to configure AI provider settings."""
    provider: Literal["openai", "anthropic", "ollama", "local"]
    api_key: Optional[str] = Field(None, description="API key for the provider")
    model_name: Optional[str] = Field(None, description="Model name to use")
    base_url: Optional[str] = Field(None, description="Base URL for local/self-hosted models")
    enabled: bool = Field(default=True, description="Whether this provider is enabled")


# ============== Response Schemas ==============

class ScanRunResponse(BaseModel):
    """Response containing scan run details."""
    id: int
    industry: str
    location: str
    max_results: int
    status: str
    search_provider: str
    ai_enabled: bool
    created_at: datetime
    updated_at: Optional[datetime] = None
    completed_at: Optional[datetime] = None
    leads_count: int = 0
    
    class Config:
        from_attributes = True


class LeadSummary(BaseModel):
    """Summary of a single lead for list views."""
    id: int
    business_name: Optional[str]
    url: str
    final_url: Optional[str]
    status: str
    status_code: Optional[int]
    
    # Scores
    redesign_need_score: Optional[float]
    sales_opportunity_score: Optional[float]
    commercial_viability_score: Optional[float]
    
    # Key issues
    critical_issues_count: int = 0
    major_issues_count: int = 0
    
    created_at: datetime
    
    class Config:
        from_attributes = True


class LeadDetail(BaseModel):
    """Full details of a single lead."""
    id: int
    run_id: int
    business_name: Optional[str]
    url: str
    final_url: Optional[str]
    industry: Optional[str]
    location: Optional[str]
    status: str
    status_code: Optional[int]
    error_message: Optional[str]
    
    # Skill 1 Data
    navigation_data: Optional[Dict[str, Any]]
    metadata: Optional[Dict[str, Any]]
    dom_metrics: Optional[Dict[str, Any]]
    visual_data: Optional[Dict[str, Any]]
    responsive_data: Optional[Dict[str, Any]]
    network_data: Optional[Dict[str, Any]]
    technology_stack: Optional[Dict[str, Any]]
    performance_metrics: Optional[Dict[str, Any]]
    accessibility_findings: Optional[Dict[str, Any]]
    seo_data: Optional[Dict[str, Any]]
    content_freshness: Optional[Dict[str, Any]]
    conversion_tasks: Optional[List[Dict[str, Any]]]
    screenshot_desktop: Optional[str]
    screenshot_mobile: Optional[str]
    
    # Skill 2 Data
    redesign_need_score: Optional[float]
    sales_opportunity_score: Optional[float]
    analysis_confidence: Optional[float]
    veto_triggered: bool
    critical_issues: Optional[List[Dict[str, Any]]]
    major_issues: Optional[List[Dict[str, Any]]]
    moderate_issues: Optional[List[Dict[str, Any]]]
    ignored_minor_issues: Optional[List[Dict[str, Any]]]
    recommended_scope: Optional[str]
    executive_summary: Optional[str]
    
    # Skill 3 Data
    commercial_viability_score: Optional[float]
    estimated_project_tier: Optional[str]
    budget_signals: Optional[List[str]]
    pitch_angle: Optional[str]
    
    # Timestamps
    created_at: datetime
    updated_at: Optional[datetime]
    collected_at: Optional[datetime]
    analyzed_at: Optional[datetime]
    
    class Config:
        from_attributes = True


class DashboardStats(BaseModel):
    """Statistics for the dashboard."""
    total_runs: int = 0
    active_runs: int = 0
    total_leads: int = 0
    high_opportunity_leads: int = 0  # redesign_need_score >= 65
    avg_redesign_score: Optional[float] = None
    avg_commercial_score: Optional[float] = None
    last_run_date: Optional[datetime] = None


class SSELogMessage(BaseModel):
    """Server-Sent Event log message."""
    event_type: Literal["log", "progress", "lead_found", "error", "complete"]
    run_id: Optional[int] = None
    lead_id: Optional[int] = None
    message: str
    timestamp: datetime
    data: Optional[Dict[str, Any]] = None


class BlocklistEntry(BaseModel):
    """Directory blocklist entry."""
    id: int
    domain_pattern: str
    category: str
    is_active: bool
    created_at: datetime
    
    class Config:
        from_attributes = True


class ExportOptions(BaseModel):
    """Options for exporting leads."""
    format: Literal["csv", "json"] = "csv"
    include_fields: Optional[List[str]] = None
    filter_min_redesign_score: Optional[float] = None
    filter_min_commercial_score: Optional[float] = None


# ============== Status/Health Schemas ==============

class HealthCheck(BaseModel):
    """Health check response."""
    status: str = "healthy"
    version: str
    database_connected: bool
    playwright_installed: bool
    ai_configured: bool
    search_provider_available: bool


class SystemStatus(BaseModel):
    """System status with detailed information."""
    app_name: str
    version: str
    debug_mode: bool
    search_provider: str
    ai_enabled: bool
    ai_provider: Optional[str]
    max_workers: int
    database_path: str
    data_directory: str
