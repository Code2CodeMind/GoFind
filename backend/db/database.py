"""
Database connection and session management.
"""
from sqlalchemy.ext.asyncio import create_async_engine, AsyncSession, async_sessionmaker
from sqlalchemy.orm import DeclarativeBase
import os

from backend.config import settings


class Base(DeclarativeBase):
    pass


# Create async engine for SQLite
engine = create_async_engine(
    f"sqlite+aiosqlite:///{settings.DATABASE_PATH}",
    echo=settings.DEBUG,
    future=True,
)

async_session_maker = async_sessionmaker(
    engine,
    class_=AsyncSession,
    expire_on_commit=False,
    autocommit=False,
    autoflush=False,
)


async def get_db() -> AsyncSession:
    """Dependency for FastAPI routes to get database session."""
    async with async_session_maker() as session:
        try:
            yield session
            await session.commit()
        except Exception:
            await session.rollback()
            raise
        finally:
            await session.close()


async def init_db():
    """Initialize database tables."""
    async with engine.begin() as conn:
        # Import models to ensure they're registered with Base
        from backend.db import models
        
        await conn.run_sync(Base.metadata.create_all)


async def seed_blocklist(db: AsyncSession):
    """Seed the directory blocklist with common directories and social media."""
    from backend.db.models import DirectoryBlocklist
    from sqlalchemy import select, text
    
    # First ensure table exists
    await db.execute(text("""
        CREATE TABLE IF NOT EXISTS directory_blocklist (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            domain_pattern VARCHAR(255) UNIQUE NOT NULL,
            category VARCHAR(100) DEFAULT 'directory',
            is_active BOOLEAN DEFAULT 1,
            created_at DATETIME DEFAULT CURRENT_TIMESTAMP
        )
    """))
    await db.commit()
    
    blocklist_patterns = [
        # Directories
        ("yelp.com", "directory"),
        ("yellowpages.com", "directory"),
        ("yp.com", "directory"),
        ("thumbtack.com", "directory"),
        ("angi.com", "directory"),
        ("homeadvisor.com", "directory"),
        ("manta.com", "directory"),
        ("superpages.com", "directory"),
        ("brownbook.net", "directory"),
        ("hotfrog.com", "directory"),
        
        # Social Media
        ("facebook.com", "social"),
        ("fb.com", "social"),
        ("instagram.com", "social"),
        ("twitter.com", "social"),
        ("x.com", "social"),
        ("linkedin.com", "social"),
        ("tiktok.com", "social"),
        ("pinterest.com", "social"),
        
        # Marketplaces
        ("amazon.com", "marketplace"),
        ("etsy.com", "marketplace"),
        ("ebay.com", "marketplace"),
        
        # Review Sites
        ("tripadvisor.com", "review"),
        ("trustpilot.com", "review"),
        ("bbb.org", "review"),
        
        # Map Listings
        ("maps.google.com", "map"),
        ("google.com/maps", "map"),
        ("bing.com/maps", "map"),
        
        # Business Platforms
        ("gmb.page", "listing"),
        ("business.site", "listing"),
        
        # Website Builders (for filtering - these are often subdomains)
        ("wixsite.com", "builder_subdomain"),
        ("wordpress.com", "builder_subdomain"),
        ("blogspot.com", "builder_subdomain"),
        ("weebly.com", "builder_subdomain"),
        ("squarespace.com", "builder_subdomain"),
    ]
    
    for pattern, category in blocklist_patterns:
        result = await db.execute(
            select(DirectoryBlocklist).where(DirectoryBlocklist.domain_pattern == pattern)
        )
        existing = result.scalar_one_or_none()
        
        if not existing:
            blocklist_entry = DirectoryBlocklist(
                domain_pattern=pattern,
                category=category,
                is_active=True
            )
            db.add(blocklist_entry)
    
    await db.commit()
