"""一次性歷史資料匯入 (非常駐, 非 cron 爬蟲).

來源: taichungsportcenter.netlify.app 背後的 Google Sheets 全館主表.
       欄位 timestamp,center,pool,gym  (timestamp 為台灣本地時間 UTC+8)

僅匯入四館 (大里/朝馬/南屯/北區) 的游泳池 & 健身房, 且 <= 2026-06-02 16:00.
本地時間轉 UTC 後寫入, 與 live 爬蟲資料對齊.

執行:  uv run python scripts/backfill_history.py
"""

import csv
import io
import sqlite3
import sys
from datetime import datetime, timedelta, timezone
from pathlib import Path

import httpx

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from core.storage import DB_PATH, _SCHEMA

CSV_URL = (
    "https://docs.google.com/spreadsheets/d/"
    "1dc9bQyHppywqpy82E-OIV4HYoXFgTcXbxNexlV4_5dE/export"
    "?format=csv&gid=840629068"
)

# 來源 center -> DB 場館前綴 (大里需對應既有「大里假期運動中心」)
NAME_MAP = {
    "大里運動中心": "大里假期運動中心",
    "朝馬運動中心": "朝馬運動中心",
    "南屯運動中心": "南屯運動中心",
    "北區運動中心": "北區運動中心",
    "長春運動中心": "長春運動中心",
}

# 來源欄位 -> (子設施名, venue_type)
METRICS = {
    "pool": ("游泳池", "swimming_pool"),
    "gym": ("健身房", "gym"),
}

CUTOFF_LOCAL = "2026-06-02 16:00:00"  # 含此刻之前 (本地時間字串比較)


def _to_utc_iso(local_str: str) -> str:
    """台灣本地時間字串 -> UTC ISO8601 (與 live 爬蟲格式一致)."""
    local = datetime.strptime(local_str, "%Y-%m-%d %H:%M:%S")
    utc = (local - timedelta(hours=8)).replace(tzinfo=timezone.utc)
    return utc.isoformat()


def _num(v: str) -> int | None:
    """空字串代表該次沒抓到 (非 0), 回 None 略過; 否則回整數."""
    v = v.strip()
    return int(v) if v.isdigit() else None


def main() -> None:
    conn = sqlite3.connect(DB_PATH)
    conn.executescript(_SCHEMA)

    # 逐館冪等保護: 某館已有 2026-06-01 前的資料 = 已 backfill 過 (live 最早 06-02), 跳過該館.
    # 可重複執行, 只補尚未匯入的場館.
    skip_prefixes = set()
    for prefix in NAME_MAP.values():
        done = conn.execute(
            "SELECT COUNT(*) FROM observations "
            "WHERE venue_name LIKE ? AND scraped_at < '2026-06-01'",
            (f"{prefix} - %",),
        ).fetchone()[0]
        if done:
            skip_prefixes.add(prefix)
    if skip_prefixes:
        print(f"[skip] 已匯入過, 跳過: {', '.join(sorted(skip_prefixes))}")

    resp = httpx.get(CSV_URL, timeout=60, follow_redirects=True)
    resp.raise_for_status()
    rows = list(csv.DictReader(io.StringIO(resp.text)))

    records: list[tuple[str, str, int, str]] = []
    skipped_empty = 0
    for r in rows:
        center = r["center"]
        if center not in NAME_MAP:
            continue
        prefix = NAME_MAP[center]
        if prefix in skip_prefixes:
            continue
        if r["timestamp"] > CUTOFF_LOCAL:
            continue
        scraped_at = _to_utc_iso(r["timestamp"])
        for col, (suffix, vtype) in METRICS.items():
            count = _num(r[col])
            if count is None:
                skipped_empty += 1
                continue
            records.append((f"{prefix} - {suffix}", vtype, count, scraped_at))

    conn.executemany(
        "INSERT INTO observations "
        "(venue_name, venue_type, people_count, scraped_at) VALUES (?, ?, ?, ?)",
        records,
    )
    conn.commit()
    conn.close()

    print(f"[done] 匯入 {len(records)} 筆歷史觀測值 (略過空值 {skipped_empty} 格) -> {DB_PATH}")


if __name__ == "__main__":
    main()
