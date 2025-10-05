import pandas as pd
import json
import os
from datetime import datetime
import numpy as np
from .validation import StockAPIResponse
from .logger import get_logger


logger = get_logger(__name__)


class StockTransformer:
    """
    A class responsible for the Transform (T) stage of the ETL pipeline.
    It handles reading raw JSON, validating it with Pydantic, cleaning the data,
    and calculating the required daily change metrics.
    """
    def __init__(self, file_path: str, extraction_timestamp: datetime):
        self.file_path = file_path
        self.extraction_timestamp = extraction_timestamp
        self.symbol = os.path.basename(file_path).split('_')[0]
        self.df = pd.DataFrame()

    def _load_raw_data(self):
        """
        Reads the raw JSON file and performs initial validation checks.
        It is designed to gracefully handle API rate limit responses.
        """
        with open(self.file_path, 'r') as f:
            data = json.load(f)

            # Check for immediate API error/limit messages
            if "Information" in data or "Error Message" in data:
                logger.warning(f"Skipping {self.symbol} - API returned info/error: {data.get('Information') or data.get('Error Message')}")
                return {}

            try:
                # Use the Pydantic model to validate the JSON structure and rename fields
                validated = StockAPIResponse.parse_obj(data)

                # Return the validated 'Time Series (Daily)' data dictionary
                return validated.time_series 
            
            except Exception as e:
                logger.warning(f"Validation error for file {self.file_path}: {e}")
                return {}
    
    def _convert_to_dataframe(self, time_series_data: dict):
        """
        Converts the validated time series dictionary (containing Pydantic objects) 
        into a clean pandas DataFrame.
        """
        if not time_series_data:
            logger.warning(f"No time series data found in file {self.file_path}")
            return False
        
        records = []
        for date_str, daily_price_model in time_series_data.items():
            # Convert Pydantic model to a standard Python dictionary
            record = daily_price_model.dict()
            record['date'] = date_str
            records.append(record)

        self.df = pd.DataFrame(records)
        # Convert the date string (validated by Pydantic) to a proper datetime object
        self.df['date'] = pd.to_datetime(self.df['date'])
        return True
    
    def _clean_and_calculate(self):
        """
        Performs the final data cleanup, calculates the required metric, 
        and removes records with corrupted/missing values.
        """
        numeric_cols_to_float = ['open_price', 'high_price', 'low_price', 'close_price']

        # Ensure correct numeric types (Pydantic already handled most of this)
        self.df[numeric_cols_to_float] = self.df[numeric_cols_to_float].astype(float)

        # Calculate the required metric: daily_change_percentage
        # Formula: ((close - open) / open) * 100
        self.df['daily_change_percentage'] = (
            (self.df['close_price'] - self.df['open_price']) / self.df['open_price']
        ) * 100

        # Add metadata columns
        self.df['symbol'] = self.symbol
        self.df['extraction_timestamp'] = self.extraction_timestamp

        # Remove infinite values (caused by division by zero)
        self.df.replace([np.inf, -np.inf], np.nan, inplace=True)
        self.df.dropna(inplace=True)

        # Final column order and selection for the database schema
        self.df = self.df[['symbol', 'date', 'open_price', 'high_price', 'low_price', 'close_price', 'volume', 'daily_change_percentage', 'extraction_timestamp']]

    def run_transformation(self):
        """
        Orchestrates the full transformation process.
        """
        try:
            raw_data = self._load_raw_data()
            if not self._convert_to_dataframe(raw_data):
                return pd.DataFrame()  
            
            self._clean_and_calculate()
            return self.df
        
        except Exception as e:
            logger.error(f"Error processing file {self.file_path}: {e}")
            return pd.DataFrame()
        
def transform_data(raw_files_paths: list):
    all_stocks_df = []
    extraction_timestamp = datetime.now()

    for file_path in raw_files_paths:
        transformer = StockTransformer(file_path, extraction_timestamp)
        stock_df = transformer.run_transformation()

        if not stock_df.empty:
            all_stocks_df.append(stock_df)

    if not all_stocks_df:
        logger.error('No valid data found in any files.')
        return pd.DataFrame()
    
    # Concatenate all individual stock DataFrames into one master DataFrame
    final_df = pd.concat(all_stocks_df, ignore_index=True)
    return final_df
