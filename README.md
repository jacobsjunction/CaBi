# CaBi

Python scripts that turn Capital Bikeshare's public trip files into monthly ridership by station and by jurisdiction, using Dask and Dask SQL for the raw data.
The charts below cover ridership per resident across the system's seven jurisdictions and the 13 stations in and around the City of Falls Church, Virginia.

Data snapshot through October 2023.

## Results

![Trips per 1,000 residents in an average month of 2023, by jurisdiction](images/trips_per_resident_2023.png)

In 2023, Washington, D.C., averaged about 450 trips a month per 1,000 residents, four times Arlington's rate and ten times Alexandria's; Montgomery, Prince George's and Fairfax counties stayed under 5.

![Trips started each month in and around Falls Church, May 2019 to Oct. 2023](images/falls_church_monthly_trips.png)

Trips from the city's stations were up 37% from June to October 2023 over the same months of 2019, but the eight stations open in both years were up only 3%; the rest is Eden Center and Founders Row, which the data counts only at their current sites.

![Trips started at each station, Jan. to Oct. 2023](images/trips_by_station_2023.png)

East Falls Church Metro, just over the city line in Arlington, started 2,738 of the 10,000 trips at these 13 stations from January to October 2023, and Founders Row was the busiest station inside the city.

The full chart packets from November 2023 are in [charts/](charts/) as PDFs, including the share of bikes available at each station by hour from August to November 2023. The per-resident PDF predates a fix to the station lookup: its Falls Church City line leaves out one of the city's stations (State Theatre, later Eden Center) and runs about 7% low.

## Data sources

- Capital Bikeshare trip history: [system data](https://capitalbikeshare.com/system-data), [file index](https://s3.amazonaws.com/capitalbikeshare-data/index.html). Used under the [Capital Bikeshare Data License Agreement](https://capitalbikeshare.com/data-license-agreement).
- Capital Bikeshare live station feed ([GBFS](https://gbfs.lyft.com/gbfs/1.1/dca-cabi/gbfs.json)): station locations and capacity, and the bike counts saved each hour.
- U.S. Census Bureau, [2020 Demographic and Housing Characteristics File](https://api.census.gov/data/2020/dec/dhc.html): population by county. The API needs a free [key](https://api.census.gov/data/key_signup.html).
- [OpenStreetMap](https://www.openstreetmap.org/copyright) through [Nominatim](https://nominatim.org/): the jurisdiction of each station. © OpenStreetMap contributors.

## Running it

Use Python 3.12; the pinned Dask stack predates 3.13.

```
pip install -r requirements.txt
```

Run the scripts from the repo root, in this order:

1. `python code/download_cabi_data.py`: downloads the monthly trip files into `raw/`. Set `start_month` and `end_month` at the top of the script, and `dl_year_files = True` for 2010 to 2017.
2. `python code/create_main_dataset.py`: combines the trip files with Dask and uses Dask SQL to keep trips that start or end at the 13 stations (`raw/start_data.csv`, `raw/end_data.csv`).
3. `python code/create_chart_packet.py`: monthly trips per station, written to `data/`. Set `mode = 'end'` for trips by end station.
4. `python code/get_stations_by_location.py`: looks up the jurisdiction of every station (`data/stations_by_location.csv`). The script waits two seconds between requests to respect Nominatim's limits, so this takes about half an hour for 878 stations.
5. `CENSUS_API_KEY=<your key> python code/get_population_data.py`: 2020 population for the seven jurisdictions (`data/population_by_place.csv`).
6. `python code/create_main_dataset_by_population.py`: monthly trips per 1,000 residents (`data/ridership_per_capita.csv`).
7. `python code/make_readme_charts.py`: the charts above, from the CSVs in `data/`. This step alone needs no downloads.

For the hourly bike supply, run `python code/save_station_status.py` once an hour (cron works) to save snapshots of the live feed into `raw/gbfs/`, then `python code/analyze_hourly_station_data.py` for the hourly charts and a GIF in `output/`.

File locations are set in `code/config.py`. Set `CABI_RAW_DIR` to keep the raw downloads, several GB for the full history, outside the repo.

The PDF chart packets were drawn with `cb`, a plotting module that is not in this repo. Without it, the scripts write their CSVs and skip the PDFs.

## License

MIT. See [LICENSE](LICENSE).
