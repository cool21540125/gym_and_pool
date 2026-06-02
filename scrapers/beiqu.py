"""臺中市北區國民運動中心 — 游泳池 & 體適能中心即時人數.

來源: https://tndcsc.com.tw/  (人數 server-side 直接寫在 HTML)
結構: <p>游泳池人數：<font>138</font> / 容留480人</p>
      <p>體適能中心人數：<font>52</font> / 容留180人</p>
"""

import httpx
from bs4 import BeautifulSoup

from core.base import Reading

VENUE = "北區運動中心"
URL = "https://tndcsc.com.tw/"


def _find_count(soup: BeautifulSoup, label: str) -> int | None:
    """找到開頭為 label 的 <p>, 取其 <font> 內數字."""
    for p in soup.find_all("p"):
        if p.get_text(strip=True).startswith(label):
            font = p.find("font")
            if font:
                return int(font.get_text(strip=True))
    return None


def scrape() -> list[Reading]:
    resp = httpx.get(URL, timeout=15, follow_redirects=True)
    resp.raise_for_status()
    soup = BeautifulSoup(resp.text, "html.parser")

    readings: list[Reading] = []

    swim = _find_count(soup, "游泳池人數")
    if swim is not None:
        readings.append(
            Reading(
                venue_name=f"{VENUE} - 游泳池",
                people_count=swim,
                venue_type="swimming_pool",
            )
        )

    gym = _find_count(soup, "體適能中心人數")
    if gym is not None:
        readings.append(
            Reading(
                venue_name=f"{VENUE} - 健身房",
                people_count=gym,
                venue_type="gym",
            )
        )

    return readings
