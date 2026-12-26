"""Fetch the free first-day samples. Run from repository root."""
from pathlib import Path
from urllib.request import urlretrieve
Path('work').mkdir(exist_ok=True)
for kind,name in [('incremental_book_L2','book'),('trades','trades')]:
    target=Path('work/'+name+'.gz')
    if not target.exists():
        urlretrieve(f'https://datasets.tardis.dev/v1/bitstamp/{kind}/2024/01/01/btcusd.csv.gz',target)

