"""範本爬蟲 — 複製此檔即可新增一個場館.

兩種常見來源各示範一段, 留下你需要的那段即可.
檔名以底線開頭 (如 _example_gym.py) 可讓 runner 略過.
"""

import httpx
from bs4 import BeautifulSoup

from core.base import Reading


def scrape() -> Reading:
    # ---- 情境 A: 場館提供 JSON API ----
    # resp = httpx.get("https://example.com/api/occupancy", timeout=10)
    # resp.raise_for_status()
    # count = resp.json()["current_people"]

    # ---- 情境 B: 從 HTML 網頁解析 ----
    resp = httpx.get("https://example.com/gym", timeout=10)
    resp.raise_for_status()
    soup = BeautifulSoup(resp.text, "html.parser")
    count = int(soup.select_one("#people-count").text.strip())

    return Reading(
        venue_name="範例健身房",
        people_count=count,
        venue_type="gym",
    )
