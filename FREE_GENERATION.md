# Free-generation smoke test (2026-12-10)
Agnes Video 2.5 Flash: https://agnes-ai.com/en/docs/agnes-video-25-flash
The normal rate is $0.025/sec; only the Angel User trial rate is $0/sec. Check the account console before every live test; use only a free key with no paid billing or paid fallback. A local confirmation flag is not a billing API guarantee.
HF LTX-2.3: https://huggingface.co/spaces/Lightricks/LTX-2-3
Use a free account without prepaid credits/overage. Quota is checked before generation. A fine-grained HF token needs billing usage read permission for the quota endpoint. The client checks the live endpoint schema and stops if it changed. Commercial use of the model, hosted service, and reference assets must be verified.
Install: python -m pip install -r requirements-free.txt and install ffmpeg/ffprobe.
Dry run: python free_video.py --provider agnes --seconds 22
Live test (after checking eligibility and no paid billing): set AGNES_API_KEY or HF_TOKEN in the environment, then python free_video.py --provider agnes --seconds 22 --live --confirm-free-account (or --provider hf). The smoke-test CLI accepts the Shorts policy length of 15–30 seconds (default 22). The Instagram Reels workflow calls hf() directly with its own reels-policy.json duration (5–8 s).
Never commit tokens or generated media. This is a test for an unbranded fictional product concept; do not publish as an actual product recommendation. No automated retries, no daily scheduled external calls, no public uploads. A completed test must be inspected for voice, likeness, product accuracy, duration and watermark.
