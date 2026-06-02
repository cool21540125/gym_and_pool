# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

健身房/游泳池即時人數爬蟲. 跑完即退出, 不常駐, 排程交由 OS cron.

## 指令

```bash
make update          # 跑一輪: 掃描全部爬蟲 → 撈人數 → 寫入 SQLite (= uv run python main.py)
uv add <pkg>         # 新增相依套件
```

執行 Python 一律用 `uv run`. 無測試框架.

## 架構

資料流: `cron → make update → main.py → core.runner.run_all() → core.storage.save()`

- **core/runner.py** — 用 `pkgutil.iter_modules` 自動掃描 `scrapers/` 下所有「非底線開頭」的模組, 逐一 import 並呼叫其 `scrape()`. **新增爬蟲無需註冊**, 丟一個 `.py` 進去即可. 單一爬蟲拋例外只會被 catch 並印 traceback, 不影響其他爬蟲.
- **core/base.py** — `Reading` dataclass (`venue_name`, `people_count`, `venue_type`). `venue_type` 限 `"gym"` | `"swimming_pool"`.
- **core/storage.py** — SQLite (`data/gym.db`), 單表 `observations`. 同一輪 `save()` 的所有 Reading **共用一個 UTC 時間戳**.
- **scrapers/*.py** — 每個場館一檔, 只需定義 `def scrape() -> Reading | list[Reading]`. `_example_gym.py` 是底線開頭的範本 (runner 略過).

## 新增爬蟲的心法

各場館揭露人數的方式不同, **動工前一定先探查資料來源**, 別假設:

| 既有範例 | 來源型態 | 對應寫法 |
|---------|---------|---------|
| `chaoma.py` | JS 打 `POST /api` 回 JSON | 直接打那支 API. 該站 TLS 憑證有缺陷 → `httpx` 需 `verify=False` |
| `beiqu.py` | server-side 寫死在 HTML | BeautifulSoup 依標籤文字定位 `<font>` 數字 |
| `dali.py` | server-side HTML, 但有桌面/手機**重複區塊** | 解析後需依場館名**去重** |

探查步驟: 先 `httpx.get` 抓原始 HTML, 搜尋人數關鍵字; 找不到數字代表是 AJAX 載入 → 在 inline script 找 `$.ajax` 的 url, 改打該 API.

命名慣例: `venue_name = "<場館> - <子設施>"` (如 `"朝馬運動中心 - 游泳池"`).
