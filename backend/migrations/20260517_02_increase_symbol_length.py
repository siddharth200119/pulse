"""
increase symbol column length in stock_price_cache
"""

from yoyo import step

__depends__ = {"20260517_01_PqZ3J-create-stock-price-cache-table"}

steps = [
    step(
        "ALTER TABLE stock_price_cache ALTER COLUMN symbol TYPE VARCHAR(25);",
        "ALTER TABLE stock_price_cache ALTER COLUMN symbol TYPE VARCHAR(10);"
    )
]
