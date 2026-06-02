"""朝馬運動中心 (台中) — 健身房 & 游泳池即時人數.

來源: POST https://cmcsc.cyc.org.tw/api
回傳: {"gym": ["在館", "容留", ...], "swim": [...]}  陣列第 0 格為目前人數.

註: 該站 TLS 憑證缺 Subject Key Identifier, 故關閉憑證驗證.
"""

import httpx

from core.base import Reading

VENUE = "朝馬運動中心"
API = "https://cmcsc.cyc.org.tw/api"


def scrape() -> list[Reading]:
    resp = httpx.post(API, timeout=15, verify=False)
    resp.raise_for_status()
    data = resp.json()

    readings: list[Reading] = []
    if data.get("gym"):
        readings.append(
            Reading(
                venue_name=f"{VENUE} - 健身房",
                people_count=int(data["gym"][0]),
                venue_type="gym",
            )
        )
    if data.get("swim"):
        readings.append(
            Reading(
                venue_name=f"{VENUE} - 游泳池",
                people_count=int(data["swim"][0]),
                venue_type="swimming_pool",
            )
        )
    return readings
