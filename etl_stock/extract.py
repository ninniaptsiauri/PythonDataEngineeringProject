import requests
import json
import os
from datetime import datetime
from .config import BASE_URL, API_KEY, STOCK_SYMBOLS, DATA_LAKE_FOLDER
from .logger import get_logger
import time


logger = get_logger(__name__)


class StockExtractor:
    """
    A robust class responsible for the Extract (E) stage of the ETL pipeline.
    It manages fetching raw daily stock data (AAPL, GOOG, MSFT) from the 
    Alpha Vantage API and persisting it locally in the "Data Lake."
    """
    def __init__(self, api_key: str, base_url: str):
        # Initialize API key and base URL securely from config.py
        self.api_key = api_key
        self.base_url = base_url
        self.run_date = datetime.now().strftime('%Y-%m-%d')

    def _fetch_stock_data(self, symbol: str, folder: str):
        """
        Fetches daily stock market data for a single symbol using the TIME_SERIES_DAILY
        endpoint and saves the raw JSON response.
        """
        params = {
            'function': 'TIME_SERIES_DAILY',
            'symbol': symbol,
            'apikey': self.api_key,
            'outputsize': 'compact',
        }

        logger.info(f"Fetching data for {symbol}...")

        try:
            response = requests.get(self.base_url, params=params)
            response.raise_for_status()
            raw_data = response.json()

            # API Check: Handles error messages resulting from rate limits or invalid calls.
            if "Error Message" in raw_data or "Note" in raw_data:
                logger.error(f"API error for symbol {symbol}: {raw_data.get('Error Message', raw_data.get('Note', 'Unknown error'))}")
                return None
            
            # Formats the filename (e.g., raw_data/AAPL_YYYY-MM-DD.json)
            file_name = os.path.join(folder, f"{symbol}_{self.run_date}.json")

            with open(file_name, 'w') as f:
                json.dump(raw_data, f, indent=4)

            logger.info(f"Data for {symbol} saved to {file_name}")
            
            # Wait for 13 seconds between requests to adhere to Alpha Vantage's 
            # 5 calls per minute limit (60s / 5 calls = 12s minimum).
            time.sleep(13)

            return file_name
        
        except requests.exceptions.RequestException as e:
            logger.error(f"Request error for symbol {symbol}: {e}")
            return None
    
    def run_extraction(self, symbols: list, folder: str):
        """Orchestrates the sequential extraction of all defined stock symbols."""
        os.makedirs(folder, exist_ok=True)
        successful_files = []

        logger.info(f"Starting extraction for {len(symbols)} symbols.")
        logger.info(f"Data will be saved to folder: {folder}")

        for symbol in symbols:
            file_path = self._fetch_stock_data(symbol, folder)
            if file_path:
                successful_files.append(file_path)

        return successful_files
    

def run_extractor():
    """Main function called by the etl_pipeline orchestrator."""
    extractor = StockExtractor(api_key=API_KEY, base_url=BASE_URL)
    extracted_files = extractor.run_extraction(symbols=STOCK_SYMBOLS, folder=DATA_LAKE_FOLDER)
    logger.info(f"Extraction completed. {len(extracted_files)} files extracted.")
    return extracted_files


if __name__ == "__main__":
    run_extractor()