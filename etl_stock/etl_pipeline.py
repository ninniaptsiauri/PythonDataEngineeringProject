import sys
from .extract import run_extractor
from .transform import transform_data
from .load import run_loader
from .logger import get_logger


logger = get_logger(__name__)


def main_etl_pipeline():
    """
    The central orchestrator for the Extract -> Transform -> Load (ETL) process.
    This function manages the sequential flow of data, ensuring error checking 
    between each stage.
    """
    logger.info("Starting ETL pipeline...")
    
    # Get raw data from the API and save to JSON files
    raw_files = run_extractor()
    if not raw_files:
        logger.error("No files extracted. Exiting ETL pipeline.")
        sys.exit(1)

    # Read JSON files, validate with Pydantic. Clean, and calculate daily metrics.
    transformed_df = transform_data(raw_files)
    if transformed_df.empty:
        logger.error("No data transformed. Exiting ETL pipeline.")
        sys.exit(1)

    # Connect to PostgreSQL and insert the clean DataFrame
    run_loader(transformed_df)

    logger.info("ETL pipeline completed successfully.")

if __name__ == "__main__":
    main_etl_pipeline()
