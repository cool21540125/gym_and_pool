"""大里假期運動中心 (室內溫水游泳池) — 健身房 & 游泳池即時人數.

來源: https://dlcscwdyg.com.tw/...  (人數 server-side 寫在 HTML)
結構: <div class="pcount">健身房<div class="notice">50</div>人 <span>容留140人</span></div>
註: 頁面含桌面/手機兩份重複區塊, 依場館名去重.
"""

import httpx
from bs4 import BeautifulSoup

from core.base import Reading

VENUE = "大里假期運動中心"
URL = (
    "https://dlcscwdyg.com.tw/"
    "%E5%A0%B4%E9%A4%A8%E4%BB%8B%E7%B4%B9/1f/"
    "%E5%AE%A4%E5%85%A7%E6%BA%AB%E6%B0%B4%E6%B8%B8%E6%B3%B3%E6%B1%A0/"
)

# 頁面標籤 -> (場館顯示名, 類型)
LABELS = {
    "健身房": ("健身房", "gym"),
    "游泳池": ("游泳池", "swimming_pool"),
}


def scrape() -> list[Reading]:
    resp = httpx.get(URL, timeout=15, follow_redirects=True)
    resp.raise_for_status()
    soup = BeautifulSoup(resp.text, "html.parser")

    seen: set[str] = set()
    readings: list[Reading] = []

    for block in soup.select(".pcount"):
        notice = block.find(class_="notice")
        if not notice:
            continue
        text = block.get_text(" ", strip=True)
        for label, (name, vtype) in LABELS.items():
            if text.startswith(label) and label not in seen:
                seen.add(label)
                readings.append(
                    Reading(
                        venue_name=f"{VENUE} - {name}",
                        people_count=int(notice.get_text(strip=True)),
                        venue_type=vtype,
                    )
                )
                break

    return readings
