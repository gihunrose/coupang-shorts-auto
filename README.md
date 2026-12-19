# 하루 생활픽 — Shorts production
Production policy: **15–30 sec, default 22** (`duration_min` / `duration_max` / `duration_default`), 9:16, max 2 public videos per Seoul calendar day, Korean human-led UGC, no fabricated experience or product claims, zero paid generation. Video structure: **3-second hook → 10–20 second problem-solving/comparison demo → 3-second profile-link CTA** (`video_structure`). Product selection prefers **KRW 30,000–150,000 problem-solving, higher-ticket niche items** instead of common low-price staples (`preferred_price_krw`, `approval_phase_price_preference_krw`, `product_selection_focus`; see TREND_SELECTION.md). Every Short carries a unique episode number **`#01`, `#19`, …** in the title and package metadata, matched by a `#NN` badge on the storefront (`episode_numbering`). The user confirmed Cloudflare storefront, profile link and activity-site registration.

## Channel separation (쿠파스 전용 채널)
- **하루 생활픽** — `@harumoodpick_kr` — https://www.youtube.com/@harumoodpick_kr
- 쿠파스(쿠팡 파트너스 쇼츠) 콘텐츠와 제휴 링크는 이 전용 브랜드 채널에서만 운영한다. 기존 이벤트 응모 겸용 계정(`@kihoonwon-c1m`, `@homepickhome`)에는 쿠파스 쇼츠를 올리지 않고, 새 채널의 영상·제휴 링크를 이벤트 응모 계정에 섞지 않는다. `production-policy.json`의 `youtube_channel`에 같은 원칙이 기록되어 있다.

## Entry point
Run `python pipeline.py` for a read-only readiness report. GitHub Actions Daily production readiness checks code and candidates at 06:00 KST (GitHub schedule may be delayed). It does not generate or publish videos.
## Verified generation and editing
Use `research/next-production.json` as candidate list. Keep authorized first-frame photos, exact product/link verification, review files and video media local, ignored by Git. Only after current free quota and commercial terms are confirmed, run `python pipeline.py --queue private_state/verified-queue.json --generate --confirmed-free-and-commercial-terms`. The local ledger limits two generation attempts daily; do not run parallel independent machines. A generated video is not approved footage. Check product fidelity, Korean audio, rights, and actual duration (15–30 sec), then create a private review JSON based on shorts-package.example.json (`episode`, `seconds`, title starting `[광고] #NN …`) plus reviewed_video_sha256 and run `python pipeline.py --package private_state/review.json`. It produces private upload-ready assets.
## Publication and catalog
vidIQ account connected with posting permission; its exact-draft approval procedure is required. Alternative: official YouTube Data API, see YOUTUBE_UPLOAD.md. Local uploader is private-only and needs separate OAuth credentials. Once a reviewed video is actually public, reconcile channel history and run the Register confirmed published product workflow with a verified receipt (including the episode number). Both history and catalog are committed together. Cloudflare integration is configured; verify each new deployment. No upload without actual reviewed media or automatic public post in this version.
## Storefront
https://pick.harumood.workers.dev puts the two most recently published products at the top as large one-tap hero cards with their `#NN` badge, and lists the remaining latest items in a grid with category filter chips and search by product name or `#19` number (`shop/README.md`).
## Known blockers
Coupang API keys are not issued; official search/deeplink clients remain disabled. Two candidate links were supplied but destination match and authorized image remain unverified. No bypass, paid fallback, self-clicking, invented links or fabricated publication. Earlier Pickle jobs must be reconciled before any new publisher is enabled.
## Links
Storefront: https://pick.harumood.workers.dev
YouTube: https://www.youtube.com/@harumoodpick_kr
Production policy: production-policy.json
