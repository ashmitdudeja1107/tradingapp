from prisma import Prisma
from prisma.models import TickerData
from typing import List
from . import schemas

async def get_all_ticker_data(db: Prisma) -> List[TickerData]:
    """Get all ticker data ordered by datetime"""
    return await db.tickerdata.find_many(
        order={'datetime': 'asc'}
    )

async def create_ticker_data(db: Prisma, ticker_data: schemas.TickerDataCreate) -> TickerData:
    """Create a new ticker data record"""
    return await db.tickerdata.create(
        data={
            'datetime': ticker_data.datetime,
            'open': ticker_data.open,
            'high': ticker_data.high,
            'low': ticker_data.low,
            'close': ticker_data.close,
            'volume': ticker_data.volume
        }
    )

async def create_bulk_ticker_data(db: Prisma, ticker_data_list: List[schemas.TickerDataCreate]) -> int:
    """Create multiple ticker data records"""
    data_dicts = [
        {
            'datetime': ticker_data.datetime,
            'open': ticker_data.open,
            'high': ticker_data.high,
            'low': ticker_data.low,
            'close': ticker_data.close,
            'volume': ticker_data.volume
        }
        for ticker_data in ticker_data_list
    ]
    
    result = await db.tickerdata.create_many(data=data_dicts)
    return result

async def delete_all_ticker_data(db: Prisma) -> int:
    """Delete all ticker data records"""
    result = await db.tickerdata.delete_many()
    return result