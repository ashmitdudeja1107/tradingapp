from pydantic import BaseModel, Field, validator
from datetime import datetime
from decimal import Decimal
from typing import List

class TickerDataBase(BaseModel):
    datetime: datetime
    open: Decimal = Field(..., gt=0, description="Opening price must be positive")
    high: Decimal = Field(..., gt=0, description="High price must be positive")
    low: Decimal = Field(..., gt=0, description="Low price must be positive")
    close: Decimal = Field(..., gt=0, description="Closing price must be positive")
    volume: int = Field(..., ge=0, description="Volume must be non-negative")

    @validator('high')
    def high_must_be_highest(cls, v, values):
        if 'low' in values and v < values['low']:
            raise ValueError('High price must be greater than or equal to low price')
        return v

    @validator('low')
    def low_must_be_lowest(cls, v, values):
        if 'high' in values and v > values['high']:
            raise ValueError('Low price must be less than or equal to high price')
        return v

class TickerDataCreate(TickerDataBase):
    pass

class TickerDataResponse(TickerDataBase):
    id: int

    class Config:
        from_attributes = True

class BulkTickerDataCreate(BaseModel):
    records: List[TickerDataCreate]

class StrategyPerformance(BaseModel):
    total_trades: int
    winning_trades: int
    losing_trades: int
    win_rate: float
    total_return: float
    signals: List[dict]