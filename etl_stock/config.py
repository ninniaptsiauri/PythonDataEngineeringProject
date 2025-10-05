import os
from dotenv import load_dotenv

# Loads environment variables (like API Keys and DB credentials) from a .env file into the environment
load_dotenv()

# - FILE SYSTEM CONFIGURATION -
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
DATA_LAKE_FOLDER = os.path.join(BASE_DIR, 'raw_data')

# --- API CONFIGURATION --
API_KEY = os.environ.get('ALPHA_VANTAGE_API_KEY')
BASE_URL = 'https://www.alphavantage.co/query'
STOCK_SYMBOLS = ['AAPL', 'GOOG', 'MSFT']

# - DATABASE CONFIGURATION (PostgreSQL) -
DB_USER = os.environ.get('DB_USER')
DB_PASSWORD = os.environ.get('DB_PASSWORD')
DB_HOST = os.environ.get('DB_HOST')
DB_PORT = os.environ.get('DB_PORT')
DB_NAME = os.environ.get('DB_NAME')
TABLE_NAME = 'stock_daily_data'

# Assembles the full SQLAlchemy connection string (PostgreSQL format).
DATABASE_URL = f'postgresql://{DB_USER}:{DB_PASSWORD}@{DB_HOST}:{DB_PORT}/{DB_NAME}'

# Ensures all necessary credentials were loaded successfully.
# If any essential variable is missing, the script halts immediately.
if not all([API_KEY, DB_USER, DB_PASSWORD, DB_HOST, DB_PORT, DB_NAME]):
    raise ValueError("One or more required environment variables are missing.")
