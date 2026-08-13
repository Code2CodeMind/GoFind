# Website Opportunity Detection Agent — Research Specification

**Version:** 1.0  
**Date:** 2026-08-13  
**Purpose:** Research-backed specification for an agent that collects observable website evidence and determines whether a website presents a credible opportunity for redesign.

---

## 1. Executive summary

The system should NOT try to answer a simplistic question such as:

> "Does this website look old?"

It should answer a more useful business question:

> "Does this website have enough meaningful, observable problems in design, usability, mobile experience, performance, accessibility, trust, content, technical maintenance, or conversion flow that a redesign or substantial modernization could reasonably create value?"

The system should therefore have two separate stages:

1. **Observation / evidence collection** — gather reproducible facts from the browser, HTTP layer, HTML/CSS/JS, rendered UI, network activity, metadata, technology fingerprints, and performance/audit tools.
2. **Opportunity analysis** — evaluate those facts against a weighted rubric, distinguish major problems from minor imperfections, account for the business type, and produce a confidence-rated redesign-opportunity assessment.

This separation is critical. The collector should collect evidence without deciding whether a site is "bad." The analyst should reason over structured evidence rather than browsing randomly.

Lighthouse is particularly useful because it provides audits for performance, accessibility, best practices, and SEO, and can be run against public pages from DevTools, PageSpeed Insights, CLI, or Node. citeturn0search2

For technology detection, public fingerprints can include HTML, scripts, HTTP headers, cookies, JavaScript variables, and other signals. Wappalyzer documents this approach and also shows that technology detection can include CMSs, frameworks, ecommerce platforms, analytics, infrastructure, and other categories. citeturn0search4turn1search4

---

# 2. What "all data" should mean

"All data from a website" is impossible and should not be the specification.

A browser cannot see everything about a site's backend, private infrastructure, database, source repository, administrator, or historical development process.

Instead define the collection boundary as:

> **All relevant, publicly observable, non-authenticated evidence available through normal browser navigation and permitted technical inspection.**

That includes:

- rendered visual evidence
- DOM/HTML
- CSS and computed styles
- JavaScript resources
- network requests
- HTTP response metadata
- cookies visible to the browser
- TLS/certificate observations
- redirects
- page metadata
- structured data
- links
- forms
- navigation
- media
- fonts
- images
- scripts
- third-party services
- technology fingerprints
- performance metrics
- accessibility audit results
- SEO audit signals
- mobile behavior
- content signals
- selected interaction behavior

It does **not** mean:

- bypassing authentication
- exploiting vulnerabilities
- accessing private dashboards
- attempting to obtain secrets
- defeating bot protection
- bypassing robots/access controls
- intrusive security testing
- collecting unnecessary personal information

The system is a website-quality and commercial-opportunity analyzer, not a penetration-testing tool.

---

# 3. Evidence architecture

Every observation should be stored with:

```text
observation_id
site_id
url
timestamp
category
metric
value
unit
source
method
confidence
evidence_reference
```

Example:

```json
{
  "category": "responsive",
  "metric": "horizontal_overflow",
  "value": true,
  "source": "browser_runtime",
  "method": "viewport_390px",
  "confidence": 0.99
}
```

This is much better than storing:

```text
website_is_bad = true
```

The latter destroys the evidence trail.

---

# 4. Collection layers

## Layer A — URL and navigation

Collect:

- original URL
- final URL
- redirect chain
- HTTP status
- protocol
- hostname
- canonical URL
- language
- page title
- meta description
- robots meta
- canonical tag
- viewport tag
- favicon
- sitemap references
- robots.txt availability
- key internal pages

A redirect should not automatically be considered a problem. Some redirects are intentional and normal.

---

# 5. Layer B — HTTP/network evidence

Capture network-level information that is available to a normal browser session.

For the main document and important assets collect:

- request URL
- method
- status code
- resource type
- content type
- response size where available
- timing
- cache information
- selected response headers
- redirect information
- request initiator
- third-party origin
- protocol information

Chrome DevTools' Network panel exposes requests, headers, responses, initiators, timing, and related information, and HAR provides a structured representation of network activity. citeturn0search10turn0search11

Useful headers/signals include:

- `server`
- `content-type`
- `cache-control`
- `content-encoding`
- `content-security-policy`
- `strict-transport-security`
- `x-content-type-options`
- `referrer-policy`
- `permissions-policy`
- selected CORS headers

Do not treat the absence of a particular security header as proof that a site requires a redesign. Security signals should be separated from UX/design signals.

The `Server` header can reveal origin-server software, but it is only one signal and may be absent or intentionally generic. citeturn1search10

---

# 6. Layer C — HTML/DOM

Collect structural information, not just raw HTML.

Important fields:

### Document structure

- HTML version/doctyping
- `<html lang>`
- `<head>`
- title
- meta description
- viewport
- canonical
- robots
- Open Graph
- Twitter/X cards
- structured data
- heading hierarchy
- landmark elements

### Semantic structure

Count and classify:

- headings
- paragraphs
- links
- buttons
- forms
- inputs
- images
- videos
- iframes
- tables
- lists
- navigation elements

### Interaction

Detect:

- buttons
- links
- menu controls
- accordions
- modals
- carousels
- tabs
- forms
- booking widgets
- chat widgets
- maps
- search
- login
- ecommerce/cart
- payment-related UI

Do not conclude that every missing component is a problem. Requirements depend heavily on business type.

---

# 7. Layer D — CSS and visual system

Collect observable design characteristics:

- viewport dimensions
- page width
- content width
- responsive breakpoints where inferable
- font families
- font sizes
- line heights
- color values
- contrast measurements
- border radius
- spacing patterns
- button dimensions
- image dimensions
- repeated layout patterns
- fixed/sticky elements
- overflow
- hidden content
- animation
- transitions
- layout shifts

The agent should preserve screenshots at standardized viewport sizes.

Recommended baseline:

```text
Desktop:
1440 × 900

Tablet:
768 × 1024

Mobile:
390 × 844
```

Add a smaller mobile test such as:

```text
320 × 700
```

because some older layouts fail only at narrow widths.

Responsive design is not merely "does the page shrink." MDN notes the importance of the viewport meta element and responsive layouts using the device's actual viewport width. citeturn0search3turn0search6

---

# 8. Layer E — visual evidence

Take standardized screenshots:

1. desktop homepage
2. mobile homepage
3. desktop key interior page
4. mobile key interior page
5. menu open
6. booking/contact flow where appropriate
7. important conversion page
8. selected error/empty states when encountered normally

The screenshots are evidence for the human reviewer and AI visual model.

The visual analyzer should inspect:

- visual hierarchy
- alignment
- spacing
- consistency
- typography
- image quality
- button prominence
- navigation clarity
- clutter
- outdated patterns
- responsive behavior
- trust presentation
- content density
- readability

Do NOT infer the exact year of a design purely from appearance.

"Looks like 2014" is a weak claim.

"Uses a fixed-width desktop layout that horizontally overflows at 390px" is strong evidence.

---

# 9. Layer F — images and media

Collect:

- image count
- dimensions
- intrinsic dimensions
- displayed dimensions
- format
- loading behavior
- alt attribute presence
- lazy loading
- large image candidates
- broken image candidates
- video presence
- autoplay
- poster image
- external media providers

Potential problems:

- extremely large image files
- tiny images stretched large
- broken images
- missing alternative text
- low-quality visual assets
- inconsistent image styles
- obsolete stock imagery

Again, image age should be treated as an inference, not a fact unless independently established.

---

# 10. Layer G — JavaScript and third-party stack

Collect public evidence for:

- frameworks
- libraries
- CMS
- ecommerce platform
- analytics
- tag managers
- advertising
- chat
- booking
- maps
- reviews
- payment providers
- CDN
- hosting-related signals
- consent management
- forms
- A/B testing
- video
- social embeds

Technology detection should use multiple fingerprints.

Wappalyzer documents fingerprints from source code, HTTP headers, cookies, JavaScript variables and other signals. citeturn0search4turn0search12

Do not claim a technology merely because a weak signal resembles it.

Use:

```text
detected
likely
possible
not detected
unknown
```

with confidence.

---

# 11. Technology-stack evidence

Create a technology inventory:

```text
CMS
Framework
Frontend
Backend signals
Ecommerce
Analytics
Tag manager
CDN
Hosting/origin signals
Fonts
Payment
Booking
Chat
Maps
Reviews
Security/SSL
Third-party services
```

For each technology:

```text
name
category
version_if_confident
evidence
confidence
first_seen_timestamp
last_seen_timestamp
```

If version detection is uncertain, do not guess.

A major technology vendor's API can accelerate this. Wappalyzer's documented lookup supports cached and live analysis, recursive crawling, technology versions, categories and additional company/metadata fields. Its documentation also notes that live recursive scans can be asynchronous and take time. citeturn1search0turn1search2

For your own system, consider vendor APIs an enrichment layer rather than your only source of truth.

---

# 12. Layer H — performance

Collect:

### Core Web Vitals

- LCP
- INP
- CLS

### Supporting metrics

- TTFB
- FCP
- total blocking time when available
- speed index when available
- total transfer size
- request count
- JavaScript size
- CSS size
- image bytes
- font bytes
- third-party bytes

Current Core Web Vitals thresholds documented by web.dev are:

| Metric | Good | Poor |
|---|---:|---:|
| LCP | ≤ 2.5 s | > 4.0 s |
| INP | ≤ 200 ms | > 500 ms |
| CLS | ≤ 0.1 | > 0.25 |

These thresholds should be treated as performance-quality signals, not automatic proof that a redesign is required. citeturn0search16turn0search1

Important distinction:

### Lab data

Your crawler can reproduce controlled tests.

### Real-user data

CrUX or equivalent real-user data can show actual user experience where available.

HTTP Archive explicitly distinguishes lab testing from real-user data and notes that visual aspects can be difficult to quantify automatically. citeturn0search8

Therefore:

```text
Lab performance ≠ real-world performance
```

Store them separately.

---

# 13. Layer I — accessibility

Use automated accessibility checks as evidence.

Collect:

- missing image alt text
- form labels
- heading structure
- landmark issues
- button/link naming
- color contrast
- keyboard focus indicators where testable
- duplicate IDs
- language declaration
- form errors
- semantic HTML issues
- ARIA misuse

Use WCAG 2.2 as the reference framework.

WCAG has Levels A, AA and AAA. citeturn0search0turn0search7

Critical rule:

> Automated accessibility testing is not equivalent to full WCAG conformance.

W3C explicitly states that determining conformance involves automated testing plus human evaluation. citeturn0search14

Therefore your output should say:

```text
Automated accessibility findings
```

not:

```text
WCAG compliant / non-compliant
```

unless a proper conformance evaluation has actually been performed.

---

# 14. Layer J — SEO/content signals

Collect:

- title
- description
- H1
- heading structure
- canonical
- robots directives
- sitemap reference
- indexability indicators
- internal links
- broken links
- image alt attributes
- structured data
- Open Graph
- language
- duplicate titles
- empty titles
- very thin pages
- outdated-looking content signals

Do not claim:

> "This site will rank badly."

Instead report:

> "The page has these observable SEO issues."

Google states that page experience is holistic and that there is no single page-experience ranking signal. citeturn1search3

---

# 15. Layer K — content freshness

This is a useful redesign signal, but it requires careful handling.

Possible evidence:

- copyright year
- dated blog posts
- event dates in the past
- expired promotions
- old opening hours
- old staff/team information
- outdated service names
- broken social links
- references to obsolete technologies
- stale announcements
- old prices

Do NOT conclude:

```text
Copyright 2018 = website built in 2018
```

Copyright text may simply have been forgotten.

Use a confidence score.

---

# 16. Layer L — conversion and business UX

This is one of the highest-value sections for your commercial model.

For the target business type, detect:

- primary CTA
- phone/contact visibility
- email/contact option
- booking
- quote request
- appointment scheduling
- online ordering
- directions
- location
- opening hours
- pricing where expected
- services
- testimonials/reviews
- trust signals
- social proof
- emergency/contact information when relevant

Then ask:

> Can a first-time visitor understand what this business does, whether it is trustworthy, and what action to take?

This should be scored relative to the business category.

A restaurant without online booking may be perfectly acceptable.

A dental clinic with no practical appointment path may have a stronger conversion problem.

---

# 17. Layer M — usability

The agent should test common tasks.

Example:

```text
Task 1:
Find contact information.

Task 2:
Find opening hours.

Task 3:
Find services.

Task 4:
Find pricing if expected.

Task 5:
Request an appointment/quote.

Task 6:
Find physical location.

Task 7:
Navigate from homepage to key service.
```

Record:

- success/failure
- number of clicks
- time
- confusing steps
- dead ends
- errors
- mobile-specific problems

This is more valuable than visual age alone.

---

# 18. What NOT to overvalue

The agent must not recommend redesign simply because:

- colors are old-fashioned
- the owner uses a simple layout
- there are few animations
- the site is not trendy
- the site does not use React
- the site uses WordPress
- the site is not a SPA
- the site has no dark mode
- the site doesn't use AI
- the site has a low technology count
- the site looks minimalist
- the site uses a template

Technology modernity is NOT the same thing as business value.

A simple HTML site can be excellent.

A modern React site can be terrible.

---

# 19. Strong redesign signals

Give greater weight to problems that affect:

### A. Core task failure

Examples:

- users cannot easily contact the business
- booking doesn't work
- important navigation is broken
- mobile layout makes core tasks difficult

### B. Major mobile failure

Examples:

- horizontal scrolling
- content clipped
- buttons unusably small
- navigation unusable
- text unreadable
- desktop layout forced onto mobile

### C. Major performance problems

Especially persistent poor Core Web Vitals and very heavy resources.

### D. Major visual/brand inconsistency

Examples:

- broken layout
- visibly obsolete assets
- inconsistent typography
- badly mismatched pages

### E. Content/business mismatch

Examples:

- outdated services
- incorrect information
- expired promotions
- obsolete contact details

### F. Weak conversion path

Examples:

- no obvious action
- difficult contact process
- confusing booking
- missing essential trust information

### G. Significant accessibility barriers

Especially issues affecting actual task completion.

---

# 20. Weak redesign signals

These should usually have low weight:

- old copyright year alone
- technology stack age alone
- lack of animations
- simple colors
- lack of gradients
- no chatbot
- no dark mode
- low Lighthouse score caused by one minor issue
- minor spacing inconsistencies
- small SEO metadata omissions

---

# 21. Recommended opportunity score

Do NOT make the final score a direct average of every technical metric.

Use weighted dimensions:

```text
Business UX / conversion        25%
Mobile usability                20%
Visual/design quality           15%
Performance                     15%
Content freshness               10%
Accessibility                   10%
Technical maintenance           5%
```

Then apply a **severity multiplier**.

For example:

```text
Critical blocker: ×1.30
Major issue:      ×1.15
Moderate issue:   ×1.00
Minor issue:      ×0.70
```

The exact weights must eventually be calibrated using real sales outcomes.

---

# 22. Business-context adjustment

The same website should not receive the same opportunity score for every industry.

Define an industry profile:

```json
{
  "industry": "dental",
  "required_tasks": [
    "find_services",
    "find_location",
    "find_contact",
    "book_appointment"
  ],
  "important_features": [
    "mobile",
    "trust",
    "booking",
    "clear_cta"
  ]
}
```

A restaurant profile would be different.

A construction company profile would be different.

A SaaS company profile would be different.

---

# 23. Confidence model

Every conclusion should include:

```text
severity
confidence
evidence_count
```

Example:

```text
Issue:
Mobile horizontal overflow

Severity:
Major

Confidence:
0.99

Evidence:
document.scrollWidth > viewport width
at 390px viewport
```

Another:

```text
Issue:
Website appears visually dated

Severity:
Moderate

Confidence:
0.68

Evidence:
human/vision assessment
plus multiple dated visual patterns
```

This prevents the AI from pretending subjective judgments are objective facts.

---

# 24. Final classification

Recommended categories:

```text
A — Strong redesign opportunity
B — Good redesign opportunity
C — Possible opportunity
D — Weak opportunity
E — Do not pursue
```

Example:

### A

Multiple major issues affecting mobile, conversion and performance.

### B

Several meaningful issues but core functionality works.

### C

Some weaknesses; redesign may help but evidence is mixed.

### D

Mostly functional; only cosmetic improvements.

### E

Modern, usable, performant and business-appropriate.

---

# 25. Evidence hierarchy

When signals conflict, prefer:

1. Direct browser behavior
2. Reproducible technical measurements
3. DOM/network evidence
4. Lighthouse/audit evidence
5. Technology fingerprints
6. Content-date signals
7. Visual inference
8. Pure AI intuition

This ordering is important.

---

# 26. Research conclusion

The strongest system is not an "old website detector."

It is a:

> **Website Opportunity Intelligence Engine**

It observes the site, evaluates its actual user/business problems, and estimates whether a redesign could plausibly create value.

That distinction should guide the entire architecture.

---

# 27. Primary research sources

- Chrome for Developers — Lighthouse. citeturn0search2
- W3C — WCAG 2.2. citeturn0search0
- W3C — WCAG conformance and testing. citeturn0search14
- web.dev — Core Web Vitals thresholds. citeturn0search16
- HTTP Archive — Web Almanac performance and methodology. citeturn0search1turn0search8
- MDN — Responsive Web Design and viewport. citeturn0search3turn0search6
- Chrome DevTools — Network panel/HAR. citeturn0search10turn0search11
- Wappalyzer — Technology detection methodology and API. citeturn0search4turn1search0
- Google Search Central — Page experience. citeturn1search3
- OWASP — Application security risk reference. citeturn0search15
