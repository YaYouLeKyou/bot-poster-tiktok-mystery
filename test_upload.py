"""Test rapide des variantes de payload pour l'init upload TikTok."""
import os
import requests
from dotenv import load_dotenv

load_dotenv()
TOKEN = os.getenv("TIKTOK_ACCESS_TOKEN")
VIDEO = "tiktok_mystery.mp4"
SIZE = os.path.getsize(VIDEO)

BASE = {"source_info": {
    "source": "FILE_UPLOAD",
    "video_size": SIZE,
    "chunk_size": SIZE,
    "total_chunk_count": 1,
}}

VARIANTS = {
    "minimal": {"post_info": {"title": "Test", "privacy_level": "SELF_ONLY"}, **BASE},
    "sans_disable": {"post_info": {"title": "Test", "privacy_level": "SELF_ONLY",
                                   "disable_duet": False, "disable_stitch": True,
                                   "disable_comment": True}, **BASE},
}

for name, payload in VARIANTS.items():
    r = requests.post(
        "https://open.tiktokapis.com/v2/post/publish/video/init/",
        headers={"Authorization": f"Bearer {TOKEN}", "Content-Type": "application/json"},
        json=payload, timeout=30,
    )
    print(f"[{name}] HTTP {r.status_code} -> {r.text[:300]}")