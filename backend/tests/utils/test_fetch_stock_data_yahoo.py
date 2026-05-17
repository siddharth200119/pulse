import pytest
import pandas as pd
from unittest.mock import patch, MagicMock
from datetime import datetime, timezone
from src.utils.fetch_stock_data_yahoo import fetch_yahoo_data

@patch("src.utils.fetch_stock_data_yahoo.yf.Ticker")
def test_fetch_yahoo_data_1m_success(mock_ticker_class):
    # Setup mock
    mock_ticker_instance = MagicMock()
    mock_ticker_class.return_value = mock_ticker_instance
    
    # Mock return DataFrame
    mock_df = pd.DataFrame({"Open": [150.0], "High": [151.0], "Low": [149.0], "Close": [150.5], "Volume": [1000]})
    mock_ticker_instance.history.return_value = mock_df
    
    target_dt = datetime(2024, 1, 15, 14, 37, 0, tzinfo=timezone.utc)
    
    # Execute
    result_df = fetch_yahoo_data("AAPL", target_dt, "1m")
    
    # Assert
    mock_ticker_class.assert_called_once_with("AAPL")
    
    # Assert history was called with expected +/- 2 day window
    mock_ticker_instance.history.assert_called_once_with(
        start="2024-01-13",
        end="2024-01-17",
        interval="1m"
    )
    
    assert not result_df.empty
    assert result_df.iloc[0]["Close"] == 150.5


@patch("src.utils.fetch_stock_data_yahoo.yf.Ticker")
def test_fetch_yahoo_data_1d_success(mock_ticker_class):
    # Setup mock
    mock_ticker_instance = MagicMock()
    mock_ticker_class.return_value = mock_ticker_instance
    
    mock_df = pd.DataFrame({"Open": [300.0], "High": [305.0], "Low": [299.0], "Close": [302.5], "Volume": [5000]})
    mock_ticker_instance.history.return_value = mock_df
    
    target_dt = datetime(2023, 5, 10, tzinfo=timezone.utc)
    
    # Execute
    result_df = fetch_yahoo_data("VFIAX", target_dt, "1d")
    
    # Assert
    mock_ticker_class.assert_called_once_with("VFIAX")
    
    # Assert history was called with expected +/- 5 day window
    mock_ticker_instance.history.assert_called_once_with(
        start="2023-05-05",
        end="2023-05-15",
        interval="1d"
    )
    
    assert not result_df.empty
    assert result_df.iloc[0]["Close"] == 302.5


@patch("src.utils.fetch_stock_data_yahoo.yf.Ticker")
def test_fetch_yahoo_data_exception(mock_ticker_class):
    # Setup mock to raise an exception
    mock_ticker_instance = MagicMock()
    mock_ticker_class.return_value = mock_ticker_instance
    mock_ticker_instance.history.side_effect = Exception("Network error")
    
    target_dt = datetime(2024, 1, 15, tzinfo=timezone.utc)
    
    # Execute and Assert
    with pytest.raises(Exception, match="Network error"):
        fetch_yahoo_data("AAPL", target_dt, "1m")
