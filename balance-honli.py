from pathlib import Path
import pandas as pd
import akshare as ak

cache_dir = Path('data/akshare')
cache_dir.mkdir(parents=True, exist_ok=True)

def get_akshare_data(symbol, start_date, end_date):
    cache_file = cache_dir / f"{symbol}.xlsx"
    if cache_file.exists():
        return pd.read_excel(cache_file)
    else:
        df = ak.stock_zh_etf_daily(symbol=symbol, start_date=start_date, end_date=end_date)
        df.to_excel(cache_file, index=False)
        return df





