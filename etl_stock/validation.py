from pydantic import BaseModel, Field, validator
from typing import Dict


class DailyData(BaseModel):
    """
    Model for individual daily stock entries inside the 'Time Series (Daily)' object.
    Field(alias="...") is used to map Alpha Vantage's non-standard keys (e.g., '1. open')
    to clean, Python-friendly attributes (e.g., open_price).
    """
    open_price: float = Field(..., alias="1. open")
    high_price: float = Field(..., alias="2. high")
    low_price: float = Field(..., alias="3. low")
    close_price: float = Field(..., alias="4. close")
    volume: int = Field(..., alias="5. volume")

    @validator('volume', pre=True)
    def volume_must_be_int(cls, v):
        """Ensures that the volume field is castable to an integer."""
        try:
            return int(v)
        except Exception:
            raise ValueError("Volume must be an integer")


class StockAPIResponse(BaseModel):
    """
    Model for the entire raw JSON structure returned by the Alpha Vantage API.
    It validates the presence of the required metadata and time series dictionary.
    """
    meta: Dict = Field(..., alias="Meta Data")
    time_series: Dict[str, DailyData] = Field(..., alias="Time Series (Daily)")

    @validator('time_series')
    def check_time_series_not_empty(cls, v):
        """Ensures the core stock data dictionary is not empty."""
        if not v:
            raise ValueError("Time Series (Daily) data is empty")
        return v
