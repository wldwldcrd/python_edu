"""Клиент для работы с ISS API Московской биржи через aiohttp."""

import aiohttp
from typing import Optional


async def fetch_json(session: aiohttp.ClientSession, url: str, params: Optional[dict] = None) -> dict:
    """Делает GET-запрос и возвращает JSON."""
    async with session.get(url, params=params) as response:
        response.raise_for_status()
        return await response.json()


async def fetch_dividends(session: aiohttp.ClientSession, ticker: str) -> list[dict]:
    """Получает историю дивидендов по тикеру."""
    url = f"http://iss.moex.com/iss/securities/{ticker}/dividends.json"
    data = await fetch_json(session, url)
    
    dividends_section = data.get("dividends", {})
    columns = dividends_section.get("columns", [])
    rows = dividends_section.get("data", [])
    
    try:
        idx_date = columns.index("registryclosedate")
        idx_value = columns.index("value")
        idx_currency = columns.index("currencyid")
    except ValueError:
        return []
    
    result = []
    for row in rows:
        result.append({
            "date": row[idx_date],
            "value": row[idx_value],
            "currency": row[idx_currency]
        })
    
    return result


async def fetch_price_dates(session: aiohttp.ClientSession, ticker: str) -> tuple[str, str]:
    """Возвращает границы доступной истории: (дата_начала, дата_конца)."""
    url = f"http://iss.moex.com/iss/history/engines/stock/markets/shares/boards/TQBR/securities/{ticker}/dates.json"
    
    data = await fetch_json(session, url)
    dates_section = data.get("dates", {})
    columns = dates_section.get("columns", [])
    rows = dates_section.get("data", [])
    
    if not rows:
        raise ValueError(f"Не удалось получить границы дат для {ticker}")
    
    idx_begin = columns.index("begin")
    idx_end = columns.index("end")
    
    return rows[0][idx_begin], rows[0][idx_end]


async def fetch_prices_page(session: aiohttp.ClientSession, ticker: str, start: int = 0) -> list[dict]:
    """
    Получает одну страницу истории котировок (максимум 100 записей).
    
    start - смещение: 0 для первой страницы, 100 для второй, и т.д.
    """
    base_url = (
        "http://iss.moex.com/iss/history/engines/stock/"
        "markets/shares/boards/TQBR/securities/{ticker}.json"
    )
    url = base_url.format(ticker=ticker)
    params = {"start": start}
    
    data = await fetch_json(session, url, params=params)
    history_section = data.get("history", {})
    columns = history_section.get("columns", [])
    rows = history_section.get("data", [])
    
    try:
        idx_date = columns.index("TRADEDATE")
        idx_close = columns.index("CLOSE")
    except ValueError:
        return []
    
    result = []
    for row in rows:
        result.append({
            "date": row[idx_date],
            "close": row[idx_close]
        })
    
    return result


async def fetch_all_prices(session: aiohttp.ClientSession, ticker: str) -> list[dict]:
    """
    Получает всю историю котировок, обходя ограничение в 100 записей.
    
    Запрашивает страницы по 100 записей, пока не получит меньше 100
    (это значит, что страница была последней).
    """
    all_prices = []
    start = 0
    page_size = 100
    
    while True:
        page = await fetch_prices_page(session, ticker, start=start)
        
        if not page:
            break
        
        all_prices.extend(page)
        
        # Если получили меньше 100 записей - это последняя страница
        if len(page) < page_size:
            break
        
        start += page_size
    
    return all_prices

