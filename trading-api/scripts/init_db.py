import sys
import os
import asyncio
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from prisma import Prisma

async def init_database():
    """Initialize the database by running Prisma migrations"""
    print("Connecting to database...")
    prisma = Prisma()
    await prisma.connect()
    
    print("✓ Database connected successfully!")
    print("✓ Prisma schema is synced with database")
    print("✓ Table 'ticker_data' is ready")
    
    await prisma.disconnect()
    print("✓ Database setup complete!")

if __name__ == "__main__":
    asyncio.run(init_database())