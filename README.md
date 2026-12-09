# UGC Shorts — free-first
Production specification: 5–8 seconds (default 7), 9:16, two clips per day. Natural Korean presenter, real product close-up, one concise CTA. No slide-only videos. Do not invent testimonials or product functions.
## Generation
First evaluate Google Flow's free allowance, subject to regional availability and commercial terms; manual export only. Alternative: own GPU running Wan2.2 or LTX-Video, with appropriate checkpoint license. No paid API fallback. Public GitHub-hosted runners are CPU-only for this design; generation cannot be guaranteed free/unattended. Use original/licensed real footage or disclosed synthetic footage with verified product match. Preserve provider watermarks. Store media and credentials privately, never commit them here.
## Editing
Install Python 3.10+, FFmpeg (drawtext support), Noto Sans CJK. Copy queue.example.json to queue.json, put authorized MP4 in media/, set verified fields only after review. Run python ugc.py queue.json. The editor crops to portrait, trims to 5–8 seconds, adds disclosure, preserves source speech and creates at most two clips. No publish operation or external generation API is enabled.
## Reference style
Problem (0–1.5s), product demonstration (1.5–5s), presenter CTA (5–7s). Use a clickable profile link page; Shorts comments/description links are not clickable.
