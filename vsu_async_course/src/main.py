"""Главный модуль: читает тикеры, получает данные из API, сохраняет в CSV."""

import asyncio
import aiohttp
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

from ticker_reader import read_tickers
from api_client import fetch_dividends, fetch_all_prices
from csv_writer import save_dividends_to_csv, save_prices_to_csv


async def process_one_ticker(
    session: aiohttp.ClientSession,
    ticker: str,
    executor: ThreadPoolExecutor,
    output_dir: str
) -> None:
    """Обрабатывает один тикер: получает данные из API и сохраняет в CSV."""
    print(f"Обрабатываю тикер: {ticker}")
    
    try:
        loop = asyncio.get_running_loop()
        
        # Получаем данные асинхронно
        dividends = await fetch_dividends(session, ticker)
        print(f"  Получено дивидендов: {len(dividends)}")
        
        prices = await fetch_all_prices(session, ticker)
        print(f"  Получено цен: {len(prices)}")
        
        # Записываем в CSV через executor (чтобы не блокировать event loop)
        dividend_file = await loop.run_in_executor(
            executor,
            save_dividends_to_csv,
            ticker,
            dividends,
            output_dir
        )
        
        price_file = await loop.run_in_executor(
            executor,
            save_prices_to_csv,
            ticker,
            prices,
            output_dir
        )
        
        print(f"  Сохранено: {dividend_file}, {price_file}")
        
    except Exception as e:
        print(f"  Ошибка при обработке {ticker}: {e}")


async def main():
    """Главная функция: читает тикеры и обрабатывает их параллельно."""
    print("Начинаю обработку тикеров...")
    print("=" * 50)
    
    executor = ThreadPoolExecutor(max_workers=4)
    
    async with aiohttp.ClientSession() as session:
        # Читаем тикеры из файла
        project_root = Path(__file__).parent.parent
        tickers_file = project_root / "data" / "config" / "tickers.txt"
        results_dir = project_root / "data" / "results"
        
        # Создаём папку для результатов, если её нет
        results_dir.mkdir(parents=True, exist_ok=True)
        
        tickers = []
        async for ticker in read_tickers(str(tickers_file)):
            tickers.append(ticker)
        
        print(f"Найдено тикеров: {len(tickers)}")
        print("=" * 50)
        
        # Обрабатываем все тикеры параллельно
        tasks = [
            process_one_ticker(session, ticker, executor, str(results_dir))
            for ticker in tickers
        ]
        await asyncio.gather(*tasks)
    
    executor.shutdown(wait=True)
    
    print("=" * 50)
    print("Обработка завершена!")


if __name__ == "__main__":
    asyncio.run(main())

