# -*- coding: utf-8 -*-
"""
Created on Sat Aug 19 16:51:36 2023

@author: jacob
"""
# Fetch county or county-equivalent for each Capital Bikeshare station

import requests
import pandas as pd
from geopy.exc import GeopyError
from geopy.geocoders import Nominatim
from time import sleep
from config import DATA_DIR

# Return the county, or the city for an independent city. None when the
# lookup fails or the address has neither.
def get_county_or_city(lat, lon):
    print(lat, lon)
    # Nominatim allows one request a second
    sleep(2)
    try:
        location = geolocator.reverse((lat, lon))
    except GeopyError as error:
        print(f'  lookup failed: {error}')
        return None
    if location is None:
        return None
    address = location.raw.get('address', {})
    return address.get('county') or address.get('city')

# Nominatim asks each app to identify itself with its own user agent. The
# default timeout is one second, which a busy server often misses.
geolocator = Nominatim(user_agent="cabi-station-jurisdictions", timeout=10)

# Station information file with coordinates
data = requests.get('https://gbfs.lyft.com/gbfs/1.1/dca-cabi/en/station_information.json').json()['data']['stations']

df = pd.DataFrame(data)

df['jurisdiction'] = [get_county_or_city(lat, lon) for lat, lon in zip(df['lat'], df['lon'])]

# Independent cities come back as a city with no county. Use the Census name
# for Falls Church so its stations join with the population data. Stations
# outside the seven jurisdictions in population_by_place.csv, such as the
# City of Fairfax, drop out of that join.
df['jurisdiction'] = df['jurisdiction'].replace('Falls Church', 'Falls Church City')

failed = df['jurisdiction'].isna().sum()
if failed:
    print(f'{failed} of {len(df)} stations have no jurisdiction. They are left blank and drop out of the per-resident numbers.')

print(df['jurisdiction'].value_counts(dropna=False))

df.to_csv(DATA_DIR / 'stations_by_location.csv', index=False)
