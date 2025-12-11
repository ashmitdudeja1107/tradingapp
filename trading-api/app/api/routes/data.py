from fastapi import APIRouter, HTTPException, Depends
from typing import List
from ... import schemas, crud
from ...database import get_db, prisma

router = APIRouter(prefix="/data", tags=["data"])

@router.get("/", response_model=List[schemas.TickerDataResponse])
async def get_all_data():
    """
    Fetch all ticker data records from the database.
    """
    try:
        data = await crud.get_all_ticker_data(prisma)
        return data
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@router.post("/", response_model=schemas.TickerDataResponse, status_code=201)
async def create_data(ticker_data: schemas.TickerDataCreate):
    """
    Add a new ticker data record to the database.
    Validates input data using Pydantic models.
    """
    try:
        new_data = await crud.create_ticker_data(prisma, ticker_data)
        return new_data
    except Exception as e:
        raise HTTPException(status_code=400, detail=str(e))

@router.post("/bulk", status_code=201)
async def create_bulk_data(bulk_data: schemas.BulkTickerDataCreate):
    """
    Add multiple ticker data records to the database at once.
    """
    try:
        count = await crud.create_bulk_ticker_data(prisma, bulk_data.records)
        return {"message": f"Successfully created {count} records"}
    except Exception as e:
        raise HTTPException(status_code=400, detail=str(e))

@router.delete("/", status_code=200)
async def delete_all_data():
    """
    Delete all ticker data records from the database.
    """
    try:
        count = await crud.delete_all_ticker_data(prisma)
        return {"message": f"Deleted {count} records"}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))