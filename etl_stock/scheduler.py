import schedule
import time
import subprocess
import sys
from .logger import get_logger


logger = get_logger(__name__)


def run_etl():
    """
    The scheduled function that executes the main ETL Pipeline.
    It uses subprocess to run etl_pipeline.py independently.
    """
    logger.info("Starting ETL process...")

    result = subprocess.run([sys.executable, "etl_pipeline.py"])
    
    if result.returncode == 0:
        logger.info("ETL process completed successfully.")
    else:
        logger.error(f"ETL process failed with return code {result.returncode}.")

# Schedule the ETL job to run daily at 10:00 AM
schedule.every().day.at("10:00").do(run_etl)

# Keep the script running to allow scheduled tasks to execute
while True:
    schedule.run_pending()
    time.sleep(60)
