"""
Database models for storing leads, runs, and analysis results.
"""
from sqlalchemy import Column, Integer, String, Float, Boolean, DateTime, Text, JSON, ForeignKey
from sqlalchemy.orm import relationship, declarative_base
from datetime import datetime

Base = declarative_base()


class ScanRun(Base):
    """Represents a single scan run initiated by the user."""
    __tablename__ = "scan_runs"
    
    id = Column(Integer, primary_key=True, index=True)
    industry = Column(String(255), nullable=False)
    location = Column(String(255), nullable=False)
    max_results = Column(Integer, default=50)
    status = Column(String(50), default="pending")  # pending, running, completed, stopped, failed
    search_provider = Column(String(50), default="duckduckgo")
    ai_enabled = Column(Boolean, default=True)
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    completed_at = Column(DateTime, nullable=True)
    error_message = Column(Text, nullable=True)
    
    # Relationships
    leads = relationship("Lead", back_populates="run", cascade="all, delete-orphan")


class Lead(Base):
    """Represents a single business lead with all analysis data."""
    __tablename__ = "leads"
    
    id = Column(Integer, primary_key=True, index=True)
    run_id = Column(Integer, ForeignKey("scan_runs.id"), nullable=False)
    
    # Business Info
    business_name = Column(String(500), nullable=True)
    url = Column(String(2048), nullable=False, index=True)
    final_url = Column(String(2048), nullable=True)
    industry = Column(String(255), nullable=True)
    location = Column(String(255), nullable=True)
    
    # Status
    status = Column(String(50), default="pending")  # pending, collected, analyzed, failed, skipped
    status_code = Column(Integer, nullable=True)
    error_message = Column(Text, nullable=True)
    
    # Navigation & Metadata (Skill 1 Output)
    navigation_data = Column(JSON, nullable=True)
    page_metadata = Column(JSON, nullable=True)  # Renamed from metadata (reserved word)
    
    # DOM Metrics (Skill 1 Output)
    dom_metrics = Column(JSON, nullable=True)
    
    # Visual/Responsive Data (Skill 1 Output)
    visual_data = Column(JSON, nullable=True)
    responsive_data = Column(JSON, nullable=True)
    
    # Network Data (Skill 1 Output)
    network_data = Column(JSON, nullable=True)
    
    # Technology Stack (Skill 1 Output)
    technology_stack = Column(JSON, nullable=True)
    
    # Performance Metrics (Skill 1 Output)
    performance_metrics = Column(JSON, nullable=True)
    
    # Accessibility Findings (Skill 1 Output)
    accessibility_findings = Column(JSON, nullable=True)
    
    # SEO Data (Skill 1 Output)
    seo_data = Column(JSON, nullable=True)
    
    # Content Freshness (Skill 1 Output)
    content_freshness = Column(JSON, nullable=True)
    
    # Conversion Tasks (Skill 1 Output)
    conversion_tasks = Column(JSON, nullable=True)
    
    # Screenshots
    screenshot_desktop = Column(String(1024), nullable=True)
    screenshot_mobile = Column(String(1024), nullable=True)
    
    # Skill 2: Redesign Opportunity Analysis
    redesign_need_score = Column(Float, nullable=True)
    sales_opportunity_score = Column(Float, nullable=True)
    analysis_confidence = Column(Float, nullable=True)
    veto_triggered = Column(Boolean, default=False)
    critical_issues = Column(JSON, nullable=True)
    major_issues = Column(JSON, nullable=True)
    moderate_issues = Column(JSON, nullable=True)
    ignored_minor_issues = Column(JSON, nullable=True)
    recommended_scope = Column(String(500), nullable=True)
    executive_summary = Column(Text, nullable=True)
    
    # Skill 3: Commercial Qualification
    commercial_viability_score = Column(Float, nullable=True)
    estimated_project_tier = Column(String(255), nullable=True)
    budget_signals = Column(JSON, nullable=True)
    pitch_angle = Column(Text, nullable=True)
    
    # Timestamps
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    collected_at = Column(DateTime, nullable=True)
    analyzed_at = Column(DateTime, nullable=True)
    
    # Relationships
    run = relationship("ScanRun", back_populates="leads")


class DirectoryBlocklist(Base):
    """Domains to exclude from scanning (directories, social media, etc.)."""
    __tablename__ = "directory_blocklist"
    
    id = Column(Integer, primary_key=True, index=True)
    domain_pattern = Column(String(255), unique=True, nullable=False, index=True)
    category = Column(String(100), default="directory")  # directory, social, marketplace, etc.
    is_active = Column(Boolean, default=True)
    created_at = Column(DateTime, default=datetime.utcnow)


class AIProviderConfig(Base):
    """Configuration for AI providers (stored for runtime selection)."""
    __tablename__ = "ai_provider_configs"
    
    id = Column(Integer, primary_key=True, index=True)
    provider_name = Column(String(50), unique=True, nullable=False)  # openai, anthropic, ollama, local
    api_key_encrypted = Column(String(512), nullable=True)
    model_name = Column(String(255), nullable=True)
    base_url = Column(String(512), nullable=True)
    is_active = Column(Boolean, default=False)
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
