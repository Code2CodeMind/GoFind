"""
Business Discovery Module - Finds businesses using search APIs.
Default: DuckDuckGo (free), with options for Serper, Google Custom Search.
"""
import asyncio
from typing import List, Dict, Any, Optional
from urllib.parse import urlparse
import re

from backend.config import settings


class BusinessDiscovery:
    """Discovers businesses using various search providers."""
    
    def __init__(self):
        self.provider = settings.SEARCH_PROVIDER
        self.blocklist = self._load_blocklist()
    
    def _load_blocklist(self) -> List[str]:
        """Load domain patterns to exclude."""
        return [
            "yelp.com",
            "yellowpages.com",
            "yp.com",
            "thumbtack.com",
            "angi.com",
            "homeadvisor.com",
            "manta.com",
            "superpages.com",
            "facebook.com",
            "instagram.com",
            "twitter.com",
            "linkedin.com",
            "maps.google.com",
            "google.com/maps",
            "bing.com/maps",
            "amazon.com",
            "etsy.com",
            "tripadvisor.com",
        ]
    
    async def search(self, industry: str, location: str, max_results: int = 50) -> List[Dict[str, Any]]:
        """Search for businesses matching criteria."""
        
        query = f"{industry} in {location}"
        
        if self.provider == "duckduckgo":
            results = await self._search_duckduckgo(query, max_results)
        elif self.provider == "serper":
            results = await self._search_serper(query, max_results)
        elif self.provider == "google_custom":
            results = await self._search_google_custom(query, max_results)
        else:
            results = await self._search_duckduckgo(query, max_results)
        
        # Filter out directories and non-business sites
        filtered = self._filter_directories(results)
        
        return filtered
    
    async def _search_duckduckgo(self, query: str, max_results: int) -> List[Dict[str, Any]]:
        """Search using DuckDuckGo (free, no API key required)."""
        try:
            from duckduckgo_search import DDGS
            
            results = []
            with DDGS() as ddgs:
                # DDGS returns results synchronously, run in executor
                loop = asyncio.get_event_loop()
                ddg_results = await loop.run_in_executor(
                    None, 
                    lambda: list(ddgs.text(query, max_results=max_results))
                )
                
                for result in ddg_results:
                    url = result.get("href", "")
                    if url:
                        results.append({
                            "title": result.get("title", ""),
                            "url": url,
                            "description": result.get("body", ""),
                            "source": "duckduckgo"
                        })
            
            return results
            
        except Exception as e:
            print(f"DuckDuckGo search error: {e}")
            return []
    
    async def _search_serper(self, query: str, max_results: int) -> List[Dict[str, Any]]:
        """Search using Serper API (requires API key)."""
        try:
            import httpx
            
            url = "https://google.serper.dev/search"
            headers = {
                "X-API-KEY": settings.SERPER_API_KEY,
                "Content-Type": "application/json"
            }
            payload = {
                "q": query,
                "num": max_results
            }
            
            async with httpx.AsyncClient() as client:
                response = await client.post(url, headers=headers, json=payload)
                response.raise_for_status()
                data = response.json()
                
                results = []
                for organic in data.get("organic", [])[:max_results]:
                    results.append({
                        "title": organic.get("title", ""),
                        "url": organic.get("link", ""),
                        "description": organic.get("snippet", ""),
                        "source": "serper"
                    })
                
                return results
                
        except Exception as e:
            print(f"Serper search error: {e}")
            return []
    
    async def _search_google_custom(self, query: str, max_results: int) -> List[Dict[str, Any]]:
        """Search using Google Custom Search JSON API."""
        try:
            import httpx
            
            url = "https://www.googleapis.com/customsearch/v1"
            params = {
                "key": settings.GOOGLE_CUSTOM_SEARCH_KEY,
                "cx": settings.GOOGLE_CUSTOM_SEARCH_ENGINE_ID,
                "q": query,
                "num": min(max_results, 10)  # Google allows max 10 per request
            }
            
            async with httpx.AsyncClient() as client:
                response = await client.get(url, params=params)
                response.raise_for_status()
                data = response.json()
                
                results = []
                for item in data.get("items", [])[:max_results]:
                    results.append({
                        "title": item.get("title", ""),
                        "url": item.get("link", ""),
                        "description": item.get("snippet", ""),
                        "source": "google_custom"
                    })
                
                return results
                
        except Exception as e:
            print(f"Google Custom Search error: {e}")
            return []
    
    def _filter_directories(self, results: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
        """Filter out directory sites and social media."""
        filtered = []
        
        for result in results:
            url = result.get("url", "")
            domain = self._extract_domain(url)
            
            # Skip if domain matches blocklist
            if any(blocked in domain for blocked in self.blocklist):
                continue
            
            # Skip common builder subdomains (unless they look like real business sites)
            if any(x in domain for x in ["wixsite.com", "wordpress.com", "blogspot.com"]):
                continue
            
            # Must have a valid URL
            if not url or not url.startswith("http"):
                continue
            
            filtered.append(result)
        
        return filtered
    
    def _extract_domain(self, url: str) -> str:
        """Extract domain from URL."""
        try:
            parsed = urlparse(url)
            return parsed.netloc.lower()
        except:
            return ""
    
    async def extract_business_name(self, title: str, url: str) -> Optional[str]:
        """Try to extract business name from title or URL."""
        # Try to extract from URL first
        domain = self._extract_domain(url)
        if domain:
            # Remove common TLDs
            name = re.sub(r'\.(com|net|org|co|io|biz|info)$', '', domain.split(':')[0])
            name = name.replace('www.', '').replace('-', ' ').title()
            if name and len(name) > 2:
                return name
        
        # Try to extract from title
        if title:
            # Remove common suffixes
            clean_title = re.sub(r' - .*$', '', title)
            clean_title = re.sub(r' \| .*$', '', clean_title)
            clean_title = clean_title.strip()
            if clean_title and len(clean_title) > 2:
                return clean_title[:100]  # Limit length
        
        return None
