"""臺中市南屯區國民運動中心 — 游泳池 & 健身房即時人數.

來源: GET https://www.ntsports.com.tw/parser.php
回傳: 純文字逗號分隔 "游泳池,健身房"  (如 "110,49")
      (首頁 JS: a=a.split(','); .z1←a[0] 游泳池; .z2←a[1] 健身房)
"""

import httpx

from core.base import Reading

VENUE = "南屯運動中心"
API = "https://www.ntsports.com.tw/parser.php"


def scrape() -> list[Reading]:
    resp = httpx.get(API, timeout=15)
    resp.raise_for_status()
    swim, gym = (int(x) for x in resp.text.strip().split(","))

    return [
        Reading(
            venue_name=f"{VENUE} - 游泳池",
            people_count=swim,
            venue_type="swimming_pool",
        ),
        Reading(
            venue_name=f"{VENUE} - 健身房",
            people_count=gym,
            venue_type="gym",
        ),
    ]
