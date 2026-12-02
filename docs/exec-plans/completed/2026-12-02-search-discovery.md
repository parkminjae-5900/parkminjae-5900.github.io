# Public funeral search discovery

## Goal
Make funeral halls, burial facilities and funeral costs discoverable through public, crawlable pages leading to Daham and Ongyeol.

## Current state
1080 funeral hall records, existing reviewed facility pages and cost guides exist. Ongyeol's facility records rely on client rendering. Province directories and burial discovery are missing.

## Requirements
Static visible records, unique canonicals, real regional groupings, dated source limitations, internal links, sitemap coverage. Preserve verification holds, noindex pilots, prices and customer flow.

## Non-goals
No invented facility facts, reviews, prices, availability, or rank guarantees. No mass thin individual pages.

## Implementation steps
1. Add a deterministic discovery generator to the existing build.
2. Publish province directories for funeral halls and burial records; connect existing guides and Ongyeol.
3. Verify static output, links, schema, desktop/mobile and deployment.

## Verification plan
Existing generator checks, Python tests, search/conversion/security checks, image checks, browser desktop/mobile and live routes. Static site has no separate lint/typecheck/build package.

## Risks
Source records are snapshots and may use old administrative names. Keep reviewed warnings and avoid current-operation assertions. Search indexing remains controlled by engines.

## Progress
- [x] Investigation
- [x] Implementation
- [x] Automated verification
- [x] Desktop verification
- [x] Mobile verification
- [x] Regression check
- [x] Final review

## Discoveries
Search Console connector subscription expired. Existing robots permits search crawling. Burial snapshot contains 1050 records collected 2026-10-26.

## Decisions
Use meaningful regional directories with actual records, retain established canonicals, and link to the interactive estimator for personal calculations.

## Final verification
Generator --check is clean. Search content (489 sitemap URLs), conversion and public security checks passed. Image repair check: 489 pages, no changes or failures. Existing family/no-hall tests (19) and new static coverage tests (2) passed. Real Chromium: 82 responsive checks at 390/1280, 36 no-JavaScript pages passed; desktop/mobile screenshots reviewed. Linux CI run 46838703572 passed the full Python suite (225 tests, conditional skips), existing guidance browser checks (284 viewports and 34 no-JS pages), new discovery checks (82 viewports and 36 no-JS pages), and calculator regressions. This resolved Windows-only fcntl/symlink test limitations. 36 new static pages cover all 1080 hall and 1050 burial identities exactly once per directory type. Existing noindex pilots preserved.

Public release: 27e5fba; mobile button refinement: 4c4c05a. All 36 live routes returned HTTP 200 with matching canonicals and index directives. The live Ongyeol deep link opened the expected burial facility. IndexNow run 46838703480 submitted 429 changed URLs, including all 36 new pages, and received HTTP 200. Pages deployments succeeded. Follow-up automatic enrichment initially raced with the existing price bot's push; a retry completed successfully and its metadata-only ordering changes were fast-forwarded locally. Mobile button refinement passed the local 82-check browser suite again and was confirmed on the live stylesheet. Additional repository-wide scheduled/repeated browser checks may continue independently.

## Remaining limitations
Search Console submission and actual engine indexing cannot be confirmed through the unavailable connector.
