"""臺中市南區長春國民運動中心 — 游泳池 & 健身房即時人數.

首頁人數由 JS 從 iframe /get_count.asp 取值填入.
get_count.asp 回傳含隱藏 input 的 HTML:
    z1_1 = 泳池目前人數, z1_2 = 泳池容留
    z2_1 = 健身房目前人數, z2_2 = 健身房容留
直接打 get_count.asp 取 input value 即可.
"""

import httpx
from bs4 import BeautifulSoup

from core.base import Reading

VENUE = "長春運動中心"
URL = "https://cccsc.wdygsports.com.tw/get_count.asp"


def _value(soup: BeautifulSoup, input_id: str) -> int | None:
    el = soup.find("input", id=input_id)
    if el is None:
        return None
    val = el.get("value", "").strip()
    return int(val) if val.isdigit() else None


def scrape() -> list[Reading]:
    resp = httpx.get(URL, timeout=15, follow_redirects=True)
    resp.raise_for_status()
    soup = BeautifulSoup(resp.text, "html.parser")

    readings: list[Reading] = []

    swim = _value(soup, "z1_1")
    if swim is not None:
        readings.append(
            Reading(
                venue_name=f"{VENUE} - 游泳池",
                people_count=swim,
                venue_type="swimming_pool",
            )
        )

    gym = _value(soup, "z2_1")
    if gym is not None:
        readings.append(
            Reading(
                venue_name=f"{VENUE} - 健身房",
                people_count=gym,
                venue_type="gym",
            )
        )

    return readings
