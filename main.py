"""cron 進入點: 跑完一輪爬取後即退出, 不常駐.

執行:  uv run python main.py
排程:  交由作業系統 cron 觸發.
"""

from core import storage
from core.runner import run_all


def main() -> None:
    readings = run_all()
    storage.save(readings)
    print(f"[done] 已寫入 {len(readings)} 筆觀測值 -> {storage.DB_PATH}")


if __name__ == "__main__":
    main()
