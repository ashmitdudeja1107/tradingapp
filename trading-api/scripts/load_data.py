import sys
import os
import asyncio
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

import pandas as pd
from datetime import datetime
from prisma import Prisma

async def load_data_from_csv(csv_file: str):
    """Load data from CSV file into database"""
    prisma = Prisma()
    await prisma.connect()
    
    try:
        # Read CSV file
        df = pd.read_csv(csv_file)
        
        # Clean column names - remove spaces and lowercase
        df.columns = df.columns.str.strip().str.lower().str.replace(' ', '_')
        
        print(f"Loaded {len(df)} records from CSV")
        print(f"Columns: {list(df.columns)}")
        
        # Clear existing data
        deleted = await prisma.tickerdata.delete_many()
        print(f"Cleared {deleted} existing records")
        
        # Prepare data for bulk insert
        records = []
        errors = 0
        
        for idx, row in df.iterrows():
            try:
                # Try to find datetime column with various possible names
                dt = None
                for col in ['datetime', 'date', 'timestamp', 'time']:
                    if col in df.columns:
                        dt = pd.to_datetime(row[col])
                        break
                
                if dt is None:
                    print(f"Warning: No datetime column found in row {idx}")
                    errors += 1
                    continue
                
                # Get OHLCV data
                open_price = float(row['open']) if 'open' in row else None
                high_price = float(row['high']) if 'high' in row else None
                low_price = float(row['low']) if 'low' in row else None
                close_price = float(row['close']) if 'close' in row else None
                volume_val = int(row['volume']) if 'volume' in row else None
                
                # Validate we have all required fields
                if None in [open_price, high_price, low_price, close_price, volume_val]:
                    print(f"Warning: Missing OHLCV data in row {idx}")
                    errors += 1
                    continue
                
                records.append({
                    'datetime': dt,
                    'open': open_price,
                    'high': high_price,
                    'low': low_price,
                    'close': close_price,
                    'volume': volume_val
                })
                
            except Exception as e:
                print(f"Error processing row {idx}: {e}")
                errors += 1
                continue
        
        # Bulk insert
        if records:
            result = await prisma.tickerdata.create_many(data=records)
            print(f"\n✓ Successfully loaded {result} records into database")
            if errors > 0:
                print(f"⚠ {errors} rows had errors and were skipped")
        else:
            print("✗ No valid records to insert")
            print("\nExpected columns: datetime (or date), open, high, low, close, volume")
            print(f"Found columns: {list(df.columns)}")
        
    except Exception as e:
        print(f"✗ Error loading data: {e}")
    finally:
        await prisma.disconnect()

async def load_data_from_excel(excel_file: str, sheet_name: str = 0):
    """Load data from Excel file into database"""
    prisma = Prisma()
    await prisma.connect()
    
    try:
        # Read Excel file
        df = pd.read_excel(excel_file, sheet_name=sheet_name)
        
        # Clean column names - remove spaces and lowercase
        df.columns = df.columns.str.strip().str.lower().str.replace(' ', '_')
        
        print(f"Loaded {len(df)} records from Excel")
        print(f"Columns: {list(df.columns)}")
        
        # Clear existing data
        deleted = await prisma.tickerdata.delete_many()
        print(f"Cleared {deleted} existing records")
        
        # Prepare data for bulk insert
        records = []
        errors = 0
        
        for idx, row in df.iterrows():
            try:
                # Try to find datetime column with various possible names
                dt = None
                for col in ['datetime', 'date', 'timestamp', 'time']:
                    if col in df.columns:
                        dt = pd.to_datetime(row[col])
                        break
                
                if dt is None:
                    print(f"Warning: No datetime column found in row {idx}")
                    errors += 1
                    continue
                
                # Get OHLCV data
                open_price = float(row['open']) if 'open' in row else None
                high_price = float(row['high']) if 'high' in row else None
                low_price = float(row['low']) if 'low' in row else None
                close_price = float(row['close']) if 'close' in row else None
                volume_val = int(row['volume']) if 'volume' in row else None
                
                # Validate we have all required fields
                if None in [open_price, high_price, low_price, close_price, volume_val]:
                    print(f"Warning: Missing OHLCV data in row {idx}")
                    errors += 1
                    continue
                
                records.append({
                    'datetime': dt,
                    'open': open_price,
                    'high': high_price,
                    'low': low_price,
                    'close': close_price,
                    'volume': volume_val
                })
                
            except Exception as e:
                print(f"Error processing row {idx}: {e}")
                errors += 1
                continue
        
        # Bulk insert
        if records:
            result = await prisma.tickerdata.create_many(data=records)
            print(f"\n✓ Successfully loaded {result} records into database")
            if errors > 0:
                print(f"⚠ {errors} rows had errors and were skipped")
        else:
            print("✗ No valid records to insert")
            print("\nExpected columns: datetime (or date), open, high, low, close, volume")
            print(f"Found columns: {list(df.columns)}")
        
    except Exception as e:
        print(f"✗ Error loading data: {e}")
    finally:
        await prisma.disconnect()

if __name__ == "__main__":
    if len(sys.argv) < 2:
        print("Usage: python load_data.py <file_path>")
        print("Supported formats: .csv, .xlsx, .xls")
        print("\nYour CSV/Excel should have these columns:")
        print("  - datetime (or date, timestamp, time)")
        print("  - open")
        print("  - high")
        print("  - low")
        print("  - close")
        print("  - volume")
        print("\nOther columns (like 'instrument') will be ignored.")
        sys.exit(1)
    
    file_path = sys.argv[1]
    
    if not os.path.exists(file_path):
        print(f"✗ File not found: {file_path}")
        sys.exit(1)
    
    if file_path.endswith('.csv'):
        asyncio.run(load_data_from_csv(file_path))
    elif file_path.endswith(('.xlsx', '.xls')):
        asyncio.run(load_data_from_excel(file_path))
    else:
        print("✗ Unsupported file format. Use .csv, .xlsx, or .xls")
        sys.exit(1)