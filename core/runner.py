"""掃描 scrapers/ 下所有爬蟲, 逐一執行並收集結果.

單一爬蟲失敗不影響其他爬蟲.
"""

import importlib
import pkgutil
import traceback

import scrapers
from core.base import Reading


def _discover_modules() -> list[str]:
    """回傳 scrapers package 下所有模組名稱 (不含底線開頭者)."""
    return [
        name
        for _, name, ispkg in pkgutil.iter_modules(scrapers.__path__)
        if not ispkg and not name.startswith("_")
    ]


def run_all() -> list[Reading]:
    """執行所有爬蟲, 回傳全部 Reading."""
    results: list[Reading] = []
    for name in _discover_modules():
        try:
            module = importlib.import_module(f"scrapers.{name}")
            scrape = getattr(module, "scrape", None)
            if scrape is None:
                print(f"[skip] scrapers.{name}: 未定義 scrape()")
                continue
            output = scrape()
            readings = output if isinstance(output, list) else [output]
            results.extend(readings)
            for r in readings:
                print(f"[ok] {name}: {r.venue_name} = {r.people_count}")
        except Exception:
            print(f"[fail] scrapers.{name}:")
            traceback.print_exc()
    return results
