import pandas as pd
import sqlite3
import logging
from datetime import datetime
import os

# Configure logging to demonstrate "Script Maintenance" and "Debugging" capabilities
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
    """Initializes the SQLite database with the required schema."""
    try:
        conn = sqlite3.connect(DB_NAME)
        cursor = conn.cursor()
        
        # Create table if not exists - Demonstrating SQL knowledge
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
        logging.info("Database schema initialized successfully.")
        return conn
    except sqlite3.Error as e:
        logging.error(f"Database error: {e}")
        return None

def ingest_data(conn):
    """
    Reads data from CSV, cleans it, and inserts into the database.
    Demonstrates 'Data Exploration' and 'ETL Operations'.
    """
    if not os.path.exists(CSV_FILE):
        logging.error(f"File {CSV_FILE} not found.")
        return

    try:
        logging.info(f"Reading data from {CSV_FILE}...")
        df = pd.read_csv(CSV_FILE)
        
        # Data Cleaning & Validation - Demonstrating 'Attention to Detail'
        # Ensure numeric columns are actually numeric
        df['Price_Per_Month'] = pd.to_numeric(df['Price_Per_Month'], errors='coerce').fillna(0)
        df['Location_Score'] = pd.to_numeric(df['Location_Score'], errors='coerce').fillna(0)
        df['Amenities_Count'] = pd.to_numeric(df['Amenities_Count'], errors='coerce').fillna(0)
        
        # Add timestamp for versioning
        current_time = datetime.now()
        
        cursor = conn.cursor()
        
        # Insert or Update logic could go here. For now, we append new snapshots.
        # Using executemany for efficiency
        
        records_to_insert = []
        for index, row in df.iterrows():
            xml_tuple = (
                row['Competitor_Name'],
                int(row['Price_Per_Month']),
                int(row['Location_Score']),
                int(row['Amenities_Count']),
                current_time
            )
            records_to_insert.append(xml_tuple)
            
        cursor.executemany('''
            INSERT INTO competitor_metrics (competitor_name, price_per_month, location_score, amenities_count, last_updated)
            VALUES (?, ?, ?, ?, ?)
        ''', records_to_insert)
        
        conn.commit()
        logging.info(f"Successfully ingested {len(records_to_insert)} records into the database.")
        
    except Exception as e:
        logging.error(f"Error during data ingestion: {e}")

def main():
    """Main execution flow."""
    logging.info("Starting ETL process...")
    conn = setup_database()
    
    if conn:
        ingest_data(conn)
        conn.close()
        logging.info("ETL process completed successfully.")
    else:
        logging.error("Failed to connect to database. ETL process aborted.")

if __name__ == "__main__":
    main()