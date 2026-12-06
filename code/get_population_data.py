# -*- coding: utf-8 -*-
"""
Created on Sun Aug 20 00:34:21 2023

@author: jacob
"""

# Fetch 2020 Census population counts for the Capital Bikeshare jurisdictions:
# Washington, DC; Arlington, VA; Alexandria, VA; Montgomery County, MD;
# Prince George's County, MD; Fairfax County, VA; and the City of Falls Church, VA.
#
# The Census API needs a free key: https://api.census.gov/data/key_signup.html
# Put it in the CENSUS_API_KEY environment variable before running this script.

import os
import sys
import requests
import pandas as pd
from config import DATA_DIR

# County FIPS codes: state (2 digits) + county (3 digits).
# Washington, DC is county 001 of state 11.
fips_codes = ["11001", "51013", "51510", "24031", "24033", "51059", "51610"]

key = os.environ.get('CENSUS_API_KEY')
if not key:
    sys.exit('Set CENSUS_API_KEY first. Get a free key at https://api.census.gov/data/key_signup.html')

data_list = []
for fips in fips_codes:
    state = fips[:2]
    county = fips[2:]
    # Total population (P1_001N) from the 2020 Demographic and Housing Characteristics file
    url = f'https://api.census.gov/data/2020/dec/dhc?get=NAME,P1_001N&for=county:{county}&in=state:{state}&key={key}'
    # A missing or bad key gets a redirect to an HTML page, so don't follow redirects
    response = requests.get(url, timeout=30, allow_redirects=False)
    if response.status_code != 200:
        sys.exit(f'The Census API refused the request for {fips} (HTTP {response.status_code}). Check CENSUS_API_KEY.')

    # The response is a list of rows. The first row is the header.
    name, pop = response.json()[1][:2]
    print(fips, name, pop)
    data_list.append([name, int(pop)])

# Convert the list of responses to a pandas dataframe
df = pd.DataFrame(data_list, columns=['place','pop_2020'])

df.to_csv(DATA_DIR / 'population_by_place.csv', index=False)
