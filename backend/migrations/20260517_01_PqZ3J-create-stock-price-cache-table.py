"""
create_stock_price_cache_table
"""

from yoyo import step

__depends__ = {}

steps = [
    step(
        """
        CREATE TABLE stock_price_cache (
            id SERIAL PRIMARY KEY,
            symbol VARCHAR(10) NOT NULL,
            interval VARCHAR(5) NOT NULL,
            timestamp TIMESTAMP WITH TIME ZONE NOT NULL,
            open DECIMAL(12,4) NOT NULL,
            high DECIMAL(12,4) NOT NULL,
            low DECIMAL(12,4) NOT NULL,
            close DECIMAL(12,4) NOT NULL,
            volume BIGINT NOT NULL,
            fetched_at TIMESTAMP WITH TIME ZONE NOT NULL,
            CONSTRAINT uq_stock_price_cache UNIQUE (symbol, interval, timestamp)
        );
        """,
        "DROP TABLE stock_price_cache;"
    ),
    step(
        """
        CREATE INDEX idx_stock_price_cache_query 
        ON stock_price_cache (symbol, interval, timestamp);
        """,
        "DROP INDEX idx_stock_price_cache_query;"
    )
]
