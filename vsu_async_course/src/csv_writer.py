"""Функции для записи данных в CSV.

Запись в файл - синхронная операция, поэтому вызываем через executor,
чтобы не блокировать event loop.
"""

import csv
from pathlib import Path
from typing import List, Dict


def save_dividends_to_csv(ticker: str, dividends: List[Dict], output_dir: str = ".") -> str:
    """Сохраняет дивиденды в CSV."""
    filename = Path(output_dir) / f"{ticker}_dividends.csv"
    
    with open(filename, "w", newline="", encoding="utf-8") as f:
        writer = csv.writer(f)
        writer.writerow(["date", "value", "currency"])
        
        for item in dividends:
            writer.writerow([
                item["date"],
                item["value"],
                item["currency"]
            ])
    
    return str(filename)


def save_prices_to_csv(ticker: str, prices: List[Dict], output_dir: str = ".") -> str:
    """Сохраняет цены закрытия в CSV."""
    filename = Path(output_dir) / f"{ticker}_prices.csv"
    
    with open(filename, "w", newline="", encoding="utf-8") as f:
        writer = csv.writer(f)
        writer.writerow(["date", "close"])
        
        for item in prices:
            writer.writerow([
                item["date"],
                item["close"]
            ])
    
    return str(filename)

