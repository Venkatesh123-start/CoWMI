import pandas as pd
import sqlite3
import logging
from datetime import datetime
import os

# Set up logging to track the ETL process. 
# This helps in debugging if the script runs automatically via cron/scheduler.
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler("etl_process.log"),
        logging.StreamHandler()
    ]
)

DB_NAME = 'market_intelligence.db'
CSV_FILE = 'market_data.csv'

def setup_database():
    """
    Creates the database table if it doesn't exist.
    Schema designed to track price/score changes over time.
    """
    try:
        conn = sqlite3.connect(DB_NAME)
        cursor = conn.cursor()
        
        # Table schema: tracks basics + last_updated for versioning
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS competitor_metrics (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                competitor_name TEXT NOT NULL,
                price_per_month INTEGER,
                location_score INTEGER,
                amenities_count INTEGER,
                last_updated TIMESTAMP
            )
        ''')
        
        conn.commit()
        return conn
    except sqlite3.Error as e:
        logging.error(f"Database setup failed: {e}")
        return None

def ingest_data(conn):
    """
    Main ETL function:
    1. Reads CSV
    2. Cleans basic errors (numeric conversion)
    3. Push data to SQLite
    """
    if not os.path.exists(CSV_FILE):
        logging.error(f"Could not find {CSV_FILE}. Please check the path.")
        return

    try:
        logging.info(f"Reading market data from {CSV_FILE}...")
        df = pd.read_csv(CSV_FILE)
        
        # Data Cleaning:
        # Sometimes Excel/CSV leaves weird characters, so enforcing numeric types here
        # fillna(0) is a safe default for now, maybe flag these later?
        df['Price_Per_Month'] = pd.to_numeric(df['Price_Per_Month'], errors='coerce').fillna(0)
        df['Location_Score'] = pd.to_numeric(df['Location_Score'], errors='coerce').fillna(0)
        df['Amenities_Count'] = pd.to_numeric(df['Amenities_Count'], errors='coerce').fillna(0)
        
        current_time = datetime.now()
        
        cursor = conn.cursor()
        
        # preparing the list of tuples for batch insertion
        records_to_insert = []
        for index, row in df.iterrows():
            record = (
                row['Competitor_Name'],
                int(row['Price_Per_Month']),
                int(row['Location_Score']),
                int(row['Amenities_Count']),
                current_time
            )
            records_to_insert.append(record)
            
        # Bulk insert is faster than loop
        cursor.executemany('''
            INSERT INTO competitor_metrics (competitor_name, price_per_month, location_score, amenities_count, last_updated)
            VALUES (?, ?, ?, ?, ?)
        ''', records_to_insert)
        
        conn.commit()
        logging.info(f"Success! Imported {len(records_to_insert)} competitor records.")
        
    except Exception as e:
        logging.error(f"Something went wrong during ingestion: {e}")

def main():
    print("--- Starting Market Data Import ---")
    conn = setup_database()
    
    if conn:
        ingest_data(conn)
        conn.close()
        print("--- Import Finished. Check etl_process.log for details. ---")
    else:
        print("CRITICAL: Database connection failed.")

if __name__ == "__main__":
    main()