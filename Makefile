.PHONY: update

# 執行一輪爬取: runner 自動掃描 scrapers/ 下所有爬蟲, 撈人數後寫入 SQLite.
# 新增爬蟲時無需改此檔, 丟一個 .py 進 scrapers/ 即可.
update:
	uv run python main.py
