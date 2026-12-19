# Profile conversion setup (pre-approval)
쿠파스 전용 채널: **하루 생활픽** @harumoodpick_kr — https://www.youtube.com/@harumoodpick_kr (separate from the event-entry accounts @kihoonwon-c1m and @homepickhome; do not put 쿠파스 Shorts or affiliate links on those accounts).
Set the channel profile link to the hosted latest-ten storefront https://pick.harumood.workers.dev. The storefront's top hero cards show the two newest products with their #NN episode badge for one-tap purchase; every Short title carries the same `[광고] #NN …` number so viewers can match or search `#19`.
Use YouTube Studio > Customization > Profile > Links for any direct links from the user's published-video handover, only after verifying destination and affiliate attribution in Partners.
- [광고] LED 돋보기 손톱깎이 — https://link.coupang.com/a/jlKw8wEKqG
- [광고] 자석 케이블 홀더 — https://link.coupang.com/a/jlLE6D1DBA
Channel description disclosure: 이 포스팅은 쿠팡 파트너스 활동의 일환으로, 이에 따른 일정액의 수수료를 제공받습니다.
Prioritize featured product first; CTA: 프로필 링크에서 상품명을 확인하세요.
No automatic redirects, link rewriting, tracking pixel, or invented affiliate link. Shorts comments/description links remain non-clickable. No GitHub Pages hosting for primarily commercial purchase-link pages. Before using a new link-hub service, confirm commercial use permission and register the activity page as required in Partners.
Publication guard: run python publication_guard.py candidate.json after reconciling history with YouTube Studio. Candidate needs product_id, product, category, optional hook_pattern. This is a preflight check only, not connected to an uploader; no guarantee against concurrent publishers. Stop the old Pickle publishing schedule before enabling a replacement publishing workflow.
