from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from .database import connect_db, disconnect_db
from .api.routes import data, strategy

app = FastAPI(
    title="Trading API",
    description="FastAPI application for ticker data management and trading strategy analysis with Prisma ORM",
    version="1.0.0"
)

# CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Database connection lifecycle
@app.on_event("startup")
async def startup():
    await connect_db()
    print("✓ Connected to database")

@app.on_event("shutdown")
async def shutdown():
    await disconnect_db()
    print("✓ Disconnected from database")

# Include routers
app.include_router(data.router)
app.include_router(strategy.router)

@app.get("/")
def root():
    return {
        "message": "Trading API with Prisma ORM",
        "version": "1.0.0",
        "endpoints": {
            "data": "/data",
            "strategy": "/strategy/performance",
            "docs": "/docs"
        }
    }

@app.get("/health")
def health_check():
    return {"status": "healthy"}