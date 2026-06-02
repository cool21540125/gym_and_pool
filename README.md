# gym 人數爬蟲

定期爬取各健身房/游泳池目前人數, 以時間序列存入 SQLite. 跑完即退出, 排程交由 OS cron.

## 結構

```
gym/
├── main.py              # cron 進入點
├── core/
│   ├── base.py          # Reading 資料結構 + 爬蟲介面
│   ├── runner.py        # 自動掃描 scrapers/ 並逐一執行
│   └── storage.py       # SQLite 寫入
├── scrapers/            # 每個場館一個 .py 檔
│   └── _example_gym.py  # 範本 (底線開頭 = runner 略過)
└── data/gym.db          # 時序資料 (自動建立)
```

## 新增一個場館

1. 複製 `scrapers/_example_gym.py` 為 `scrapers/<場館名>.py` (不要底線開頭)
2. 實作 `scrape()`, 回傳 `Reading` 或 `list[Reading]`

```python
from core.base import Reading

def scrape() -> Reading:
    ...
    return Reading(venue_name="某健身房", people_count=人數, venue_type="gym")
```

runner 會自動掃描 `scrapers/` 下所有非底線開頭的檔案, 無需註冊.

## 執行

```bash
uv run python main.py
```

## 排程 (crontab 範例: 每 30 分鐘一次)

```cron
*/30 * * * * cd /Users/weibyapps/proj/gym && /path/to/uv run python main.py >> data/cron.log 2>&1
```

## 資料表

```
observations(id, venue_name, venue_type, people_count, scraped_at)
```

`scraped_at` 為 UTC ISO8601. 同一輪所有場館共用同一個時間戳.
