# Trend-driven product selection

Select two candidates per day based on recent dated evidence. Initial scoring weights: demand 30, short-form evidence 25, visual demonstration 20, conversion potential 15, generation feasibility 10. Scores are editorial estimates, not official sales or predicted views. Record source dates/URLs, actual ranking or view counts only if supported, and missing evidence. Compare seasonal and evergreen candidates; avoid unverified medical, safety, or performance claims. Don't choose by affiliate commission alone. Reassess weights with actual watch/swipe, retention, clicks and conversions once available. Research files must contain no keys, private account data, or unlicensed assets. During pre-approval use manually issued links only; do not invent links. Candidate categories are not approved SKUs. Require actual item verification, authorized first frame, genuine link and human review before publication. No paid generation.

## Product profile (2026-12-19 revision)

- **Price band:** prefer KRW 30,000–150,000 problem-solving, higher-ticket niche items (`preferred_price_krw` in production-policy.json). Common KRW 10,000–30,000 staple goods (generic organizers, cheap disposables) are no longer the default. The band is a preference, not a hard cutoff: never inflate price or claims to fit it; verify the actual selling price on the product page.
- **Type:** one product that visibly solves one specific household or self-care problem, or a side-by-side comparison that needs time to be convincing (before/after, A vs B, step-by-step installation). Prefer items whose value is easier to understand with a real 10–20 second demonstration than with a 3-second glimpse.
- **Avoid:** impulse-only low-price items with no demonstration, and any medical/safety/performance claim that cannot be verified from the listing or manufacturer documentation.
- **Audience:** still 40–70; choose items that age group actually buys and would search for when the problem appears.

## Video format (2026-12-19 revision)

- Length **15–30 seconds, default 22** (`duration_min`, `duration_max`, `duration_default`). Do not submit 5–8 second clips to the Shorts pipeline.
- Structure: **3-second hook → 10–20 second problem-solving/comparison demo → 3-second profile-link CTA** (`video_structure`). The hook names the problem or the surprising result; the demo shows the product working (or compares options) instead of only holding it up; the last 3 seconds point to the storefront.
- A candidate that cannot fill the demo honestly for 10–20 seconds without repeating itself or inventing claims should be rejected at selection time.

## Episode number and storefront matching (2026-12-19 revision)

- Every Short gets a unique sequential number `#01`, `#02`, … (`episode_numbering`; `#19` was the last used on 2026-12-19, `#11` stays unused and numbers are never reused).
- Put the number in the YouTube title right after the ad tag: `[광고] #20 문틈 바람 막는 실리콘 문풍지`. The same number goes into the Shorts package `episode` field, the upload metadata, and the storefront catalog row (`episode`).
- The storefront shows the `#NN` badge on the latest hero cards and every grid card, and search accepts `#19` or `19`. Keep the title number, the package `episode` and the catalog `episode` identical so a viewer who just watched the Short can tap the matching number instead of typing the product name.
