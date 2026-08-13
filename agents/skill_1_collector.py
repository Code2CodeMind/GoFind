"""
Skill 1: Website Evidence Collector
Uses Playwright to collect structured evidence from websites.
"""
import asyncio
import json
import os
from datetime import datetime
from typing import Dict, Any, Optional, List
from pathlib import Path

from playwright.async_api import async_playwright, Page, Browser, BrowserContext

# stealth_async may not be available in all versions
try:
    from playwright_stealth import stealth_async
    HAS_STEALTH = True
except ImportError:
    HAS_STEALTH = False
    print("playwright_stealth not available, running without stealth mode")


class Skill1EvidenceCollector:
    """
    Collects comprehensive website evidence using Playwright.
    Follows the specification from 02_skill_website_evidence_collector.md
    """
    
    def __init__(self, screenshots_dir: str = "./data/screenshots"):
        self.screenshots_dir = Path(screenshots_dir)
        self.screenshots_dir.mkdir(parents=True, exist_ok=True)
        
        # Viewports as specified
        self.desktop_viewport = {"width": 1440, "height": 900}
        self.mobile_viewport = {"width": 390, "height": 844}
        self.small_mobile_viewport = {"width": 320, "height": 700}
        
        # Cookie banner selectors to block
        self.cookie_banner_selectors = [
            "#onetrust-consent-sdk",
            ".cc-window",
            ".cookie-consent",
            "#cookie-banner",
            ".gdpr-cookie",
            "[aria-label='Cookie consent']",
        ]
    
    async def collect(self, url: str, business_context: Optional[Dict[str, str]] = None) -> Dict[str, Any]:
        """
        Main collection method. Returns structured evidence JSON.
        """
        result = {
            "url": url,
            "timestamp": datetime.utcnow().isoformat(),
            "business_context": business_context or {},
            "collection_warnings": [],
        }
        
        browser = None
        try:
            async with async_playwright() as p:
                browser = await p.chromium.launch(
                    headless=True,
                    args=[
                        "--disable-blink-features=AutomationControlled",
                        "--no-sandbox",
                        "--disable-dev-shm-usage",
                    ]
                )
                
                context = await browser.new_context(
                    viewport=self.desktop_viewport,
                    user_agent="Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36"
                )
                
                # Apply stealth mode if available
                if HAS_STEALTH:
                    await stealth_async(context)
                
                page = await context.new_page()
                
                # Set timeout
                page.set_default_timeout(30000)
                
                # Enable request interception for HAR-like data
                network_data = []
                page.on("request", lambda req: network_data.append({
                    "url": req.url,
                    "method": req.method,
                    "resource_type": req.resource_type,
                    "timestamp": datetime.utcnow().isoformat(),
                }))
                
                # Navigate and collect
                await self._collect_navigation(page, url, result)
                await self._collect_metadata(page, result)
                await self._collect_dom_structure(page, result)
                await self._collect_visual_desktop(page, url, result)
                await self._collect_visual_mobile(page, url, result)
                await self._collect_network(page, network_data, result)
                await self._collect_technology_stack(page, result)
                await self._collect_performance(page, result)
                await self._collect_accessibility(page, result)
                await self._collect_seo(page, result)
                await self._collect_content_freshness(page, result)
                await self._collect_conversion_tasks(page, business_context, result)
                
                result["network_data"] = self._summarize_network(network_data)
                
        except Exception as e:
            result["error"] = str(e)
            result["status"] = "failed"
        finally:
            if browser:
                await browser.close()
        
        return result
    
    async def _collect_navigation(self, page: Page, url: str, result: Dict):
        """Collect URL and navigation information."""
        try:
            redirects = []
            
            page.on("response", lambda response: redirects.append(response.url))
            
            response = await page.goto(url, wait_until="networkidle", timeout=30000)
            
            result["navigation"] = {
                "original_url": url,
                "final_url": page.url,
                "status_code": response.status if response else None,
                "redirect_chain": list(set(redirects)),
                "protocol": page.url.split(":")[0] if ":" in page.url else "https",
            }
            result["status_code"] = response.status if response else None
            
        except Exception as e:
            result["navigation"] = {"error": str(e)}
            result["collection_warnings"].append(f"Navigation failed: {str(e)}")
    
    async def _collect_metadata(self, page: Page, result: Dict):
        """Extract page metadata."""
        try:
            metadata = await page.evaluate("""
                () => {
                    return {
                        title: document.title,
                        description: document.querySelector('meta[name="description"]')?.content || null,
                        canonical: document.querySelector('link[rel="canonical"]')?.href || null,
                        robots: document.querySelector('meta[name="robots"]')?.content || null,
                        viewport: document.querySelector('meta[name="viewport"]')?.content || null,
                        language: document.documentElement.lang || null,
                        og_title: document.querySelector('meta[property="og:title"]')?.content || null,
                        og_description: document.querySelector('meta[property="og:description"]')?.content || null,
                        og_image: document.querySelector('meta[property="og:image"]')?.content || null,
                        twitter_card: document.querySelector('meta[name="twitter:card"]')?.content || null,
                    };
                }
            """)
            result["metadata"] = metadata
        except Exception as e:
            result["metadata"] = {"error": str(e)}
    
    async def _collect_dom_structure(self, page: Page, result: Dict):
        """Extract DOM structure metrics."""
        try:
            dom_metrics = await page.evaluate("""
                () => {
                    const headings = {
                        h1: document.querySelectorAll('h1').length,
                        h2: document.querySelectorAll('h2').length,
                        h3: document.querySelectorAll('h3').length,
                        h4: document.querySelectorAll('h4').length,
                        h5: document.querySelectorAll('h5').length,
                        h6: document.querySelectorAll('h6').length,
                    };
                    
                    const forms = document.querySelectorAll('form');
                    let forms_with_labels = 0;
                    forms.forEach(form => {
                        const inputs = form.querySelectorAll('input, textarea, select');
                        inputs.forEach(input => {
                            const id = input.id;
                            const name = input.name;
                            const aria_label = input.getAttribute('aria-label');
                            const has_label = id && document.querySelector(`label[for="${id}"]`) ||
                                            name && document.querySelector(`label[for="${name}"]`) ||
                                            aria_label !== null;
                            if (has_label) forms_with_labels++;
                        });
                    });
                    
                    return {
                        headings: headings,
                        total_links: document.querySelectorAll('a[href]').length,
                        total_images: document.querySelectorAll('img').length,
                        images_without_alt: document.querySelectorAll('img:not([alt])').length,
                        form_count: forms.length,
                        forms_with_labels: forms_with_labels,
                        button_count: document.querySelectorAll('button, [role="button"]').length,
                        has_viewport_meta: !!document.querySelector('meta[name="viewport"]'),
                        main_elements: {
                            nav: document.querySelectorAll('nav').length,
                            main: document.querySelectorAll('main').length,
                            footer: document.querySelectorAll('footer').length,
                            header: document.querySelectorAll('header').length,
                        },
                    };
                }
            """)
            result["dom_metrics"] = dom_metrics
        except Exception as e:
            result["dom_metrics"] = {"error": str(e)}
    
    async def _collect_visual_desktop(self, page: Page, url: str, result: Dict):
        """Collect desktop visual evidence."""
        try:
            await page.setViewportSize(self.desktop_viewport)
            
            # Check for horizontal overflow
            overflow_check = await page.evaluate("""
                () => {
                    return {
                        viewport_width: window.innerWidth,
                        document_width: document.documentElement.scrollWidth,
                        has_horizontal_overflow: document.documentElement.scrollWidth > window.innerWidth,
                        page_height: document.documentElement.scrollHeight,
                    };
                }
            """)
            
            result["visual_desktop"] = overflow_check
            
            # Take screenshot
            screenshot_path = self.screenshots_dir / f"desktop_{hash(url)}.png"
            await page.screenshot(path=str(screenshot_path), full_page=False)
            result["screenshot_desktop"] = str(screenshot_path)
            
        except Exception as e:
            result["visual_desktop"] = {"error": str(e)}
            result["collection_warnings"].append(f"Desktop visual collection failed: {str(e)}")
    
    async def _collect_visual_mobile(self, page: Page, url: str, result: Dict):
        """Collect mobile visual evidence."""
        try:
            await page.setViewportSize(self.mobile_viewport)
            
            # Check for mobile responsiveness issues
            mobile_check = await page.evaluate("""
                () => {
                    return {
                        viewport_width: window.innerWidth,
                        document_width: document.documentElement.scrollWidth,
                        has_horizontal_overflow: document.documentElement.scrollWidth > window.innerWidth,
                        overflow_amount: document.documentElement.scrollWidth - window.innerWidth,
                        page_height: document.documentElement.scrollHeight,
                    };
                }
            """)
            
            result["responsive_data"] = {
                "mobile_viewport": self.mobile_viewport,
                **mobile_check,
            }
            
            # Take screenshot
            screenshot_path = self.screenshots_dir / f"mobile_{hash(url)}.png"
            await page.screenshot(path=str(screenshot_path), full_page=False)
            result["screenshot_mobile"] = str(screenshot_path)
            
            # Test small mobile viewport too
            await page.setViewportSize(self.small_mobile_viewport)
            small_mobile_check = await page.evaluate("""
                () => {
                    return {
                        viewport_width: window.innerWidth,
                        has_horizontal_overflow: document.documentElement.scrollWidth > window.innerWidth,
                    };
                }
            """)
            result["responsive_data"]["small_mobile_overflow"] = small_mobile_check.get("has_horizontal_overflow", False)
            
        except Exception as e:
            result["responsive_data"] = {"error": str(e)}
            result["collection_warnings"].append(f"Mobile visual collection failed: {str(e)}")
    
    async def _collect_network(self, page: Page, network_data: List, result: Dict):
        """Network data is collected via event listeners and summarized."""
        pass  # Already handled in main collect method
    
    def _summarize_network(self, network_data: List) -> Dict:
        """Summarize network requests."""
        if not network_data:
            return {"total_requests": 0}
        
        total_requests = len(network_data)
        third_party_requests = sum(1 for req in network_data if "google" in req["url"].lower() or 
                                   "facebook" in req["url"].lower() or
                                   "analytics" in req["url"].lower())
        
        resource_types = {}
        for req in network_data:
            rt = req.get("resource_type", "other")
            resource_types[rt] = resource_types.get(rt, 0) + 1
        
        return {
            "total_requests": total_requests,
            "third_party_requests": third_party_requests,
            "first_party_requests": total_requests - third_party_requests,
            "resource_types": resource_types,
        }
    
    async def _collect_technology_stack(self, page: Page, result: Dict):
        """Detect technology stack from fingerprints."""
        try:
            tech_stack = await page.evaluate("""
                () => {
                    const technologies = {};
                    
                    // CMS Detection
                    if (window.wpContent || document.querySelector('.wp-content')) {
                        technologies.cms = { name: "WordPress", confidence: 0.9 };
                    }
                    if (window.joomla) {
                        technologies.cms = { name: "Joomla", confidence: 0.9 };
                    }
                    if (window.drupalSettings) {
                        technologies.cms = { name: "Drupal", confidence: 0.9 };
                    }
                    
                    // Ecommerce
                    if (window.shopify) {
                        technologies.ecommerce = { name: "Shopify", confidence: 0.95 };
                    }
                    if (window.wc_wp_theme_enabled) {
                        technologies.ecommerce = { name: "WooCommerce", confidence: 0.9 };
                    }
                    if (window.Magento) {
                        technologies.ecommerce = { name: "Magento", confidence: 0.9 };
                    }
                    
                    // Frontend Frameworks
                    if (window.React) {
                        technologies.frontend = { name: "React", confidence: 0.95 };
                    }
                    if (window.Vue) {
                        technologies.frontend = { name: "Vue.js", confidence: 0.95 };
                    }
                    if (window.angular) {
                        technologies.frontend = { name: "Angular", confidence: 0.9 };
                    }
                    if (window.__NEXT_DATA__) {
                        technologies.frontend = { name: "Next.js", confidence: 0.95 };
                    }
                    
                    // Analytics
                    const analytics = [];
                    if (window.ga || window.google_tag_manager || window.gtag) {
                        analytics.push("Google Analytics");
                    }
                    if (window.fbq) {
                        analytics.push("Facebook Pixel");
                    }
                    if (window.hotjar) {
                        analytics.push("Hotjar");
                    }
                    if (analytics.length > 0) {
                        technologies.analytics = analytics;
                    }
                    
                    // Check script sources for common CDNs and services
                    const scripts = document.querySelectorAll('script[src]');
                    const scriptSources = Array.from(scripts).map(s => s.src);
                    
                    if (scriptSources.some(s => s.includes('cloudflare'))) {
                        technologies.cdn = { name: "Cloudflare", confidence: 0.9 };
                    }
                    
                    return technologies;
                }
            """)
            
            # Also check headers if available
            result["technology_stack"] = tech_stack
            
        except Exception as e:
            result["technology_stack"] = {"error": str(e)}
    
    async def _collect_performance(self, page: Page, result: Dict):
        """Collect performance metrics using Navigation Timing API."""
        try:
            performance_metrics = await page.evaluate("""
                () => {
                    const timing = performance.timing;
                    const navigation = performance.getEntriesByType('navigation')[0];
                    
                    return {
                        ttfb: timing.responseStart - timing.requestStart,
                        dom_content_loaded: timing.domContentLoadedEventEnd - timing.navigationStart,
                        page_load_time: timing.loadEventEnd - timing.navigationStart,
                        first_paint: performance.getEntriesByType('paint')
                            .find(p => p.name === 'first-paint')?.startTime || null,
                        first_contentful_paint: performance.getEntriesByType('paint')
                            .find(p => p.name === 'first-contentful-paint')?.startTime || null,
                        transfer_size: navigation?.transferSize || 0,
                        encoded_body_size: navigation?.encodedBodySize || 0,
                        decoded_body_size: navigation?.decodedBodySize || 0,
                    };
                }
            """)
            
            # Estimate LCP (simplified)
            lcp_estimate = performance_metrics.get('first_contentful_paint')
            if lcp_estimate:
                lcp_estimate = lcp_estimate * 1.2  # Rough estimate
            
            result["performance_metrics"] = {
                **performance_metrics,
                "lcp_estimate_seconds": lcp_estimate / 1000 if lcp_estimate else None,
            }
            
        except Exception as e:
            result["performance_metrics"] = {"error": str(e)}
    
    async def _collect_accessibility(self, page: Page, result: Dict):
        """Collect basic accessibility findings."""
        try:
            accessibility_findings = await page.evaluate("""
                () => {
                    const issues = {
                        missing_alt: [],
                        missing_form_labels: [],
                        missing_lang: !document.documentElement.lang,
                        empty_links: [],
                        missing_headings: false,
                    };
                    
                    // Check images without alt
                    const images = document.querySelectorAll('img');
                    images.forEach(img => {
                        if (!img.alt || img.alt.trim() === '') {
                            issues.missing_alt.push(img.src || 'unnamed image');
                        }
                    });
                    
                    // Check form labels
                    const inputs = document.querySelectorAll('input:not([type="hidden"]), textarea, select');
                    inputs.forEach(input => {
                        const id = input.id;
                        const name = input.name;
                        const aria_label = input.getAttribute('aria-label');
                        const has_label = (id && document.querySelector(`label[for="${id}"]`)) ||
                                         (name && document.querySelector(`label[for="${name}"]`)) ||
                                         aria_label !== null;
                        if (!has_label) {
                            issues.missing_form_labels.push(input.type || 'input');
                        }
                    });
                    
                    // Check empty links
                    const links = document.querySelectorAll('a[href]');
                    links.forEach(link => {
                        if (!link.textContent.trim() && !link.getAttribute('aria-label')) {
                            issues.empty_links.push(link.href);
                        }
                    });
                    
                    // Check heading hierarchy
                    const h1_count = document.querySelectorAll('h1').length;
                    if (h1_count === 0) {
                        issues.missing_headings = true;
                    }
                    
                    return {
                        ...issues,
                        missing_alt_count: issues.missing_alt.length,
                        missing_form_labels_count: issues.missing_form_labels.length,
                        empty_links_count: issues.empty_links.length,
                        images_missing_alt_pct: (issues.missing_alt.length / Math.max(1, images.length)) * 100,
                    };
                }
            """)
            
            result["accessibility_findings"] = accessibility_findings
            
        except Exception as e:
            result["accessibility_findings"] = {"error": str(e)}
    
    async def _collect_seo(self, page: Page, result: Dict):
        """Collect SEO-related data."""
        try:
            seo_data = await page.evaluate("""
                () => {
                    return {
                        has_title: !!document.title && document.title.trim().length > 0,
                        title_length: document.title?.length || 0,
                        has_meta_description: !!document.querySelector('meta[name="description"]'),
                        meta_description_length: document.querySelector('meta[name="description"]')?.content?.length || 0,
                        has_canonical: !!document.querySelector('link[rel="canonical"]'),
                        has_robots_meta: !!document.querySelector('meta[name="robots"]'),
                        has_h1: document.querySelectorAll('h1').length > 0,
                        h1_count: document.querySelectorAll('h1').length,
                        internal_links: document.querySelectorAll('a[href^="/"], a[href^="' + window.location.origin + '"]').length,
                        external_links: document.querySelectorAll('a[href^="http"]').length,
                        broken_links_detected: false,  // Would need actual HTTP checks
                        has_sitemap_reference: !!Array.from(document.links).some(l => l.href.includes('sitemap')),
                        structured_data_present: !!document.querySelector('script[type="application/ld+json"]'),
                        open_graph_present: !!document.querySelector('meta[property="og:title"]'),
                        twitter_cards_present: !!document.querySelector('meta[name="twitter:card"]'),
                    };
                }
            """)
            
            result["seo_data"] = seo_data
            
        except Exception as e:
            result["seo_data"] = {"error": str(e)}
    
    async def _collect_content_freshness(self, page: Page, result: Dict):
        """Look for content freshness signals."""
        try:
            freshness_signals = await page.evaluate("""
                () => {
                    const signals = {
                        copyright_year: null,
                        dates_found: [],
                        last_updated_meta: null,
                    };
                    
                    // Look for copyright year
                    const footerText = document.querySelector('footer')?.textContent || 
                                      document.body.textContent || '';
                    const yearMatch = footerText.match(/\\b(19|20)\\d{2}\\b/g);
                    if (yearMatch) {
                        const years = yearMatch.map(y => parseInt(y)).filter(y => y <= new Date().getFullYear());
                        if (years.length > 0) {
                            signals.copyright_year = Math.max(...years);
                        }
                    }
                    
                    // Look for date meta tags
                    const dateMetas = [
                        'last-modified',
                        'date',
                        'pubdate',
                        'article:published_time',
                        'article:modified_time'
                    ];
                    dateMetas.forEach(name => {
                        const meta = document.querySelector(`meta[name="${name}"], meta[property="${name}"]`);
                        if (meta?.content) {
                            signals.dates_found.push(meta.content);
                        }
                    });
                    
                    return signals;
                }
            """)
            
            result["content_freshness"] = freshness_signals
            
        except Exception as e:
            result["content_freshness"] = {"error": str(e)}
    
    async def _collect_conversion_tasks(self, page: Page, business_context: Optional[Dict], result: Dict):
        """Test key conversion tasks based on business type."""
        try:
            tasks_results = []
            
            # Generic tasks to test
            tasks = [
                {"name": "find_contact", "description": "Find contact information"},
                {"name": "find_phone", "description": "Find phone number"},
                {"name": "find_location", "description": "Find physical location/address"},
                {"name": "find_services", "description": "Find services offered"},
            ]
            
            # Business-specific tasks
            if business_context:
                industry = business_context.get("industry", "").lower()
                if any(x in industry for x in ["dentist", "clinic", "medical", "doctor"]):
                    tasks.append({"name": "find_booking", "description": "Find appointment booking"})
                elif any(x in industry for x in ["restaurant", "cafe", "food"]):
                    tasks.append({"name": "find_menu", "description": "Find menu"})
                    tasks.append({"name": "find_reservation", "description": "Find reservation option"})
            
            # Execute task checks
            for task in tasks:
                task_result = await self._check_task(page, task)
                tasks_results.append(task_result)
            
            result["conversion_tasks"] = tasks_results
            
        except Exception as e:
            result["conversion_tasks"] = [{"error": str(e)}]
    
    async def _check_task(self, page: Page, task: Dict) -> Dict:
        """Check if a specific task can be completed."""
        task_name = task["name"]
        
        checks = {
            "find_contact": """
                () => {
                    const contactLinks = document.querySelectorAll('a[href*="contact"], a[href*="about"]');
                    const contactText = document.body.textContent.toLowerCase().includes('contact');
                    return {
                        found: contactLinks.length > 0 || contactText,
                        steps: 1,
                    };
                }
            """,
            "find_phone": """
                () => {
                    const phonePattern = /\\b(?:\\+?\\d{1,3}[\\s.-]?)?(?:\\(?\\d{3}\\)?[\\s.-]?)?\\d{3}[\\s.-]?\\d{4}\\b/;
                    const hasPhone = phonePattern.test(document.body.textContent);
                    return {
                        found: hasPhone,
                        steps: 1,
                    };
                }
            """,
            "find_location": """
                () => {
                    const hasAddress = /\\d+\\s+[A-Za-z]+\\s+(Street|St|Avenue|Ave|Road|Rd|Boulevard|Blvd|Drive|Dr|Lane|Ln)/i.test(document.body.textContent) ||
                                      document.querySelector('[itemprop="address"]') !== null;
                    return {
                        found: hasAddress,
                        steps: 1,
                    };
                }
            """,
            "find_services": """
                () => {
                    const servicesKeywords = ['services', 'offerings', 'what we do', 'treatments', 'menu'];
                    const hasServices = servicesKeywords.some(kw => 
                        document.body.textContent.toLowerCase().includes(kw)
                    );
                    return {
                        found: hasServices,
                        steps: 1,
                    };
                }
            """,
        }
        
        try:
            check_script = checks.get(task_name, "() => ({ found: false, error: 'Unknown task' })")
            task_result = await page.evaluate(check_script)
            return {
                "task": task_name,
                "description": task["description"],
                **task_result,
            }
        except Exception as e:
            return {
                "task": task_name,
                "description": task["description"],
                "found": False,
                "error": str(e),
            }


# Example usage
async def main():
    collector = Skill1EvidenceCollector()
    result = await collector.collect("https://example.com")
    print(json.dumps(result, indent=2, default=str))


if __name__ == "__main__":
    asyncio.run(main())
