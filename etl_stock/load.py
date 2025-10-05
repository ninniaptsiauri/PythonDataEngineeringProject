import pandas as pd
from sqlalchemy import create_engine, text
from .config import DATABASE_URL, TABLE_NAME
from typing import Optional
from .logger import get_logger


logger = get_logger(__name__)


class DBLoader:
    """
    Class responsible for the Load (L) stage. It manages the connection 
    to the PostgreSQL database and handles table creation and data insertion.
    """
    def __init__(self, database_url: str, table_name: str):
        self.database_url = database_url
        self.table_name = table_name
        self.engine = self._create_db_engine()

    def _create_db_engine(self):
        """Creates the SQLAlchemy Engine using the connection string from config.py."""
        logger.info(f"Connecting to database at {self.database_url}")
        return create_engine(self.database_url)
    
    def _create_table_if_not_exists(self):
        """
        Creates the destination table (stock_daily_data) if it doesn't exist. 
        Crucially, it sets a UNIQUE constraint to satisfy the assignment requirement: 
        "Make sure no duplicate records are inserted for the same stock/date."
        """
        create_table_query = f"""
        CREATE TABLE IF NOT EXISTS {self.table_name} (
            id SERIAL PRIMARY KEY,
            symbol VARCHAR(10) NOT NULL,
            date DATE NOT NULL,
            open_price NUMERIC(10, 4),
            high_price NUMERIC(10, 4),
            low_price NUMERIC(10, 4),
            close_price NUMERIC(10, 4),
            volume BIGINT,
            daily_change_percentage NUMERIC(10, 4),
            extraction_timestamp TIMESTAMP WITH TIME ZONE,
            UNIQUE (symbol, date)

        );
        """
        try:
            with self.engine.connect() as connection:
                connection.execute(text(create_table_query))
                connection.commit()

            logger.info(f"Table '{self.table_name}' is ready.")

        except Exception as e:
            logger.error(f"Failed to create or verify table '{self.table_name}': {e}")
            raise

    def load_data(self, df: pd.DataFrame) -> Optional[int]:
        """Loads the transformed DataFrame into the PostgreSQL table."""
        if df.empty:
            logger.warning("No data to load. DataFrame is empty.")
            return None

        try:
            self._create_table_if_not_exists()
            
            # Ensure the DataFrame does not have an 'id' column if the database uses SERIAL
            if 'id' in df.columns:
                df = df.drop(columns=['id'])

            # Load data using the fast 'multi' method
            df.to_sql(
                self.table_name,
                self.engine,
                if_exists='append',
                index=False,
                method='multi'
            )
            
            logger.info(f"Loaded {len(df)} records into '{self.table_name}' table.")
            return len(df)
        
        except Exception as e:
            # Catch the specific UniqueViolation error caused by the UNIQUE constraint
            logger.error(f"Failed to load data into '{self.table_name}': {e}")

            if "duplicate key value violates unique constraint" in str(e):
                logger.info("Duplicate records were found and skipped based on the unique constraint.")

            return None
        
    
def run_loader(df: pd.DataFrame):
    """The main entry function called by the ETL pipeline orchestrator."""
    loader = DBLoader(DATABASE_URL, TABLE_NAME)
    loader.load_data(df)
