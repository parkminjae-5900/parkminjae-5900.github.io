# Customer estimate flow
## Goal
Unify homepage estimate actions under 장례비용 알아보기 and connect the public Ongyeol estimate with readable mobile navigation.
## Current state
Homepage has two legacy estimators and a dynamically injected extra estimator funnel. Ongyeol has five working stages and separate Sites/R2 hosting.
## Requirements
One homepage estimate destination; clear next/back, unknown choices, total and excluded-cost guidance, home return. Preserve source-link removal.
## Non-goals
No changes to prices, calculation rules, customer data storage, payment, or official logo.
## Implementation steps
1. Isolate latest main in worktree and inspect current flow.
2. Unify homepage links and suppress redundant homepage funnel.
3. Add persistent Ongyeol navigation and plain-language support.
4. Validate desktop/mobile and publish both sites.
## Verification plan
Run repository verification scripts, JS syntax checks, desktop 1280 and mobile 390 browser checks, end-to-end estimate navigation, image and console checks. Static site has no package build/lint/typecheck configuration.
## Risks
Sticky controls may overlap chat widget; preserve original navigation guards and explicit assumptions for unknown values. Main receives automated data commits; rebase before push.
## Progress
- [x] Investigation
- [x] Implementation
- [x] Automated verification
- [x] Desktop verification
- [x] Mobile verification
- [x] Regression check
- [x] Final review
## Discoveries
Homepage repo is parkminjae-5900/parkminjae-5900.github.io, main. Ongyeol assets exist in R2; updated small text assets can be bundled in the Worker to make publication atomic.
## Decisions
Keep existing five stages to preserve calculations; group their labels into clear customer tasks. Preserve legacy pages for existing inbound links.
## Final verification
JS syntax checks, verify-seo-conversion.mjs, verify-search-content.mjs (400 public pages / 453 sitemap URLs), verify-public-security.mjs all passed. Browser checks at 390 and 1280 widths found no horizontal overflow or broken visible images; no console errors. Unknown choices, next/back and final estimate verified. Publication verification follows.
## Remaining limitations
No customer record, booking or payment integration added.
