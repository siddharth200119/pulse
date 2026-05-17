import asyncio
from src.utils.indian_mutual_funds import search_indian_mutual_funds_token

async def main():
    print("Search 'VFIAX':", await search_indian_mutual_funds_token("VFIAX"))
    print("Search '125497':", await search_indian_mutual_funds_token("125497"))
    print("Search 'HDFC Top 100':", await search_indian_mutual_funds_token("HDFC Top 100"))

asyncio.run(main())
