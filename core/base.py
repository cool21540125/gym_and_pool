"""爬蟲共用介面.

每個場館爬蟲 = scrapers/ 下的一個獨立 .py 檔.
該檔案只需定義一個函式:

    def scrape() -> Reading | list[Reading]:
        ...

runner 會自動掃描並呼叫. 回傳 Reading 或 Reading 串列皆可.
"""

from dataclasses import dataclass
from typing import Literal

VenueType = Literal["gym", "swimming_pool"]


@dataclass
class Reading:
    """一筆人數觀測值."""

    venue_name: str
    people_count: int
    venue_type: VenueType = "gym"
