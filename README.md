# 하루 생활픽 — Shorts production
Production policy: 5–8 sec, default 7, 9:16, max 2 public videos per Seoul calendar day, Korean human-led UGC, no fabricated experience or product claims, zero paid generation. The user confirmed Cloudflare storefront, profile link and activity-site registration.
## Entry point
Run `python pipeline.py` for a read-only readiness report. GitHub Actions Daily production readiness checks code and candidates at 06:00 KST (GitHub schedule may be delayed). It does not generate or publish videos.
## Verified generation and editing
Use `research/next-production.json` as candidate list. Keep authorized first-frame photos, exact product/link verification, review files and video media local, ignored by Git. Only after current free quota and commercial terms are confirmed, run `python pipeline.py --queue private_state/verified-queue.json --generate --confirmed-free-and-commercial-terms`. The local ledger limits two generation attempts daily; do not run parallel independent machines. A generated video is not approved footage. Check product fidelity, Korean audio, rights, and actual duration, then create a private review JSON based on shorts-package.example.json plus reviewed_video_sha256 and run `python pipeline.py --package private_state/review.json`. It produces private upload-ready assets.
## Publication and catalog
vidIQ account connected with posting permission; its exact-draft approval procedure is required. Alternative: official YouTube Data API, see YOUTUBE_UPLOAD.md. Local uploader is private-only and needs separate OAuth credentials. Once a reviewed video is actually public, reconcile channel history and run the Register confirmed published product workflow with a verified receipt. Both history and catalog are committed together. Cloudflare integration is configured; verify each new deployment. No upload without actual reviewed media or automatic public post in this version.
## Known blockers
Coupang API keys are not issued; official search/deeplink clients remain disabled. Two candidate links were supplied but destination match and authorized image remain unverified. No bypass, paid fallback, self-clicking, invented links or fabricated publication. Earlier Pickle jobs must be reconciled before any new publisher is enabled.
## Links
Storefront: https://coupang-shorts-auto.gihunrose2.workers.dev
YouTube: https://www.youtube.com/@kihoonwon-c1m
Production policy: production-policy.json
