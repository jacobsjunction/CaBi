"""Save one snapshot of Capital Bikeshare's live station feeds.

analyze_hourly_station_data.py reads these snapshots from raw/gbfs/. Run
this script once an hour, for example from cron:

    0 * * * * /path/to/python /path/to/CaBi/code/save_station_status.py
"""
import datetime
import requests
from config import GBFS_DIR

FEED = 'https://gbfs.lyft.com/gbfs/1.1/dca-cabi/en/{}.json'

stamp = datetime.datetime.now().strftime('%Y%m%d_%H%M')

# Bikes and docks available at every station right now
status = requests.get(FEED.format('station_status'), timeout=30)
status.raise_for_status()
(GBFS_DIR / f'{stamp}_station_status.json').write_bytes(status.content)

# Station names and capacity; keep only the latest copy
info = requests.get(FEED.format('station_information'), timeout=30)
info.raise_for_status()
(GBFS_DIR / 'station_information.json').write_bytes(info.content)

print(f'Saved {stamp}_station_status.json')
