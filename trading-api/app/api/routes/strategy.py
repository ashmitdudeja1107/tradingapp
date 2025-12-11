from fastapi import APIRouter, HTTPException
from ... import schemas, crud
from ...database import prisma
from ...strategies.moving_average import MovingAverageCrossoverStrategy
import os

router = APIRouter(prefix="/strategy", tags=["strategy"])

@router.get("/performance", response_model=schemas.StrategyPerformance)
async def get_strategy_performance(
    short_window: int = int(os.getenv("SHORT_WINDOW", 10)),
    long_window: int = int(os.getenv("LONG_WINDOW", 30))
):
    """
    Calculate and return the performance of the Moving Average Crossover Strategy.
    
    Parameters:
    - short_window: Period for short-term moving average (default: 10)
    - long_window: Period for long-term moving average (default: 30)
    """
    try:
        # Fetch all data from database
        data = await crud.get_all_ticker_data(prisma)
        
        if not data:
            raise HTTPException(status_code=404, detail="No data found in database")
        
        if len(data) < long_window:
            raise HTTPException(
                status_code=400,
                detail=f"Insufficient data. Need at least {long_window} records for long window calculation"
            )
        
        
        data_dict = [
            {
                'datetime': record.datetime,
                'open': record.open,
                'high': record.high,
                'low': record.low,
                'close': record.close,
                'volume': record.volume
            }
            for record in data
        ]
        
        # Calculate strategy performance
        strategy = MovingAverageCrossoverStrategy(short_window=short_window, long_window=long_window)
        performance = strategy.calculate_performance(data_dict)
        
        return performance
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))