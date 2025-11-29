"""Асинхронный генератор для чтения тикеров из файла."""

import asyncio
from pathlib import Path


async def read_tickers(file_path: str):
    """
    Читает тикеры из файла построчно.
    
    Используется как async generator - вызывать через async for.
    """
    path = Path(file_path)
    
    if not path.exists():
        raise FileNotFoundError(f"Файл {file_path} не найден")
    
    lines = path.read_text(encoding="utf-8").splitlines()
    
    for line in lines:
        ticker = line.strip()
        if not ticker:
            continue
        
        # Отдаём управление event loop, чтобы другие корутины могли работать
        await asyncio.sleep(0)
        yield ticker

