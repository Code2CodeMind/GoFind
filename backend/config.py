"""
Configuration settings for the Website Opportunity Intelligence Engine.
All settings can be overridden via environment variables.
"""
from pydantic_settings import BaseSettings
from typing import Optional, Literal
import os


class Settings(BaseSettings):
    # Application
    APP_NAME: str = "Website Opportunity Intelligence Engine"
    APP_VERSION: str = "1.0.0"
    DEBUG: bool = False
    
    # Server
    HOST: str = "0.0.0.0"
    PORT: int = 8000
    
    # Database
    DATABASE_PATH: str = "./data/leads.db"
    
    # Data directories
    DATA_DIR: str = "./data"
    SCREENSHOTS_DIR: str = "./data/screenshots"
    EXPORTS_DIR: str = "./data/exports"
    
    # Search API Configuration
    SEARCH_PROVIDER: Literal["duckduckgo", "serper", "google_custom", "duckduckgo_api"] = "duckduckgo"
    SERPER_API_KEY: Optional[str] = None
    GOOGLE_CUSTOM_SEARCH_KEY: Optional[str] = None
    GOOGLE_CUSTOM_SEARCH_ENGINE_ID: Optional[str] = None
    
    # AI/LLM Configuration
    AI_ENABLED: bool = True
    AI_PROVIDER: Literal["openai", "anthropic", "ollama", "local"] = "openai"
    OPENAI_API_KEY: Optional[str] = None
    OPENAI_MODEL: str = "gpt-4o-mini"
    ANTHROPIC_API_KEY: Optional[str] = None
    ANTHROPIC_MODEL: str = "claude-3-haiku-20240307"
    OLLAMA_BASE_URL: str = "http://localhost:11434"
    OLLAMA_MODEL: str = "llama2"
    LOCAL_LLM_ENDPOINT: Optional[str] = None
    LOCAL_LLM_MODEL: Optional[str] = None
    
    # Playwright Configuration
    PLAYWRIGHT_HEADLESS: bool = True
    PLAYWRIGHT_TIMEOUT_MS: int = 30000
    PLAYWRIGHT_MAX_WORKERS: int = 5
    PLAYWRIGHT_STEALTH: bool = True
    
    # Viewports
    DESKTOP_WIDTH: int = 1440
    DESKTOP_HEIGHT: int = 900
    MOBILE_WIDTH: int = 390
    MOBILE_HEIGHT: int = 844
    
    # Scoring
    REDESIGN_SCORE_THRESHOLD: float = 45.0  # Minimum score to consider as opportunity
    COMMERCIAL_SCORE_THRESHOLD: float = 40.0
    
    class Config:
        env_file = ".env"
        case_sensitive = False


settings = Settings()
