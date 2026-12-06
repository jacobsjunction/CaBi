"""Draw the charts in the README from the CSVs in data/.

Needs only pandas and matplotlib; no trip downloads. Writes PNGs to images/
and prints the numbers the README quotes.
"""
import matplotlib
matplotlib.use('Agg')
import matplotlib.dates as mdates
import matplotlib.pyplot as plt
from matplotlib.ticker import StrMethodFormatter
import pandas as pd
from config import REPO_DIR, DATA_DIR

IMAGES = REPO_DIR / 'images'
IMAGES.mkdir(exist_ok=True)

CITY = '#69369E'      # stations in the City of Falls Church
NEARBY = '#eb6834'    # the three stations just outside it
INK = '#1f1f1f'
MUTED = '#5f5e5a'
GRID = '#e4e3df'

plt.rcParams.update({
    'font.size': 11, 'axes.edgecolor': GRID, 'axes.labelcolor': MUTED,
    'xtick.color': MUTED, 'ytick.color': MUTED, 'text.color': INK,
    'axes.spines.top': False, 'axes.spines.right': False,
})

CITY_STATIONS = ['founders_row', 'eden_center', 'n_oak_w_broad', 'penn_park', 'e_fairfax_s_wash',
                 'w_broad_little', 'n_roosevelt', 's_maple_s_wash', 'city_hall', 'w_columbia_n_wash']
NEARBY_STATIONS = ['efc_metro', 'wod_trail', 'wfc_metro']
NAMES = {
    'efc_metro': 'East Falls Church Metro', 'wod_trail': 'W&OD Trail & Langston Blvd',
    'wfc_metro': 'West Falls Church Metro', 'founders_row': 'Founders Row',
    'eden_center': 'Eden Center', 'n_oak_w_broad': 'N Oak St & W Broad St',
    'penn_park': 'Pennsylvania Ave & Park Ave', 'e_fairfax_s_wash': 'E Fairfax St & S Washington St',
    'w_broad_little': 'W Broad St & Little Falls St', 'n_roosevelt': 'N Roosevelt St & Roosevelt Blvd',
    's_maple_s_wash': 'S Maple Ave & S Washington St', 'city_hall': 'City Hall / Park Ave',
    'w_columbia_n_wash': 'W Columbia St & N Washington St',
}


def note(fig, text):
    fig.text(0.01, 0.015, text, fontsize=8.5, color=MUTED, ha='left', va='bottom')


def save(fig, name):
    path = IMAGES / name
    fig.savefig(path, dpi=110, facecolor='white')
    plt.close(fig)
    print('wrote', path.relative_to(REPO_DIR))


# 1. Trips per 1,000 residents by jurisdiction, average month of 2023
per_cap = pd.read_csv(DATA_DIR / 'ridership_per_capita.csv')
per_cap = per_cap[per_cap['date'].between('2023-01', '2023-10')]
rate = per_cap.groupby('jurisdiction')['rider_rate'].mean().sort_values()
rate = rate.rename(index={'Washington': 'Washington, D.C.'})
print('\nTrips per 1,000 residents, average month, Jan. to Oct. 2023')
print(rate.round(1).to_string())

fig, ax = plt.subplots(figsize=(8, 4.2))
bars = ax.barh(rate.index, rate.values, color=CITY, height=0.62)
for bar, value in zip(bars, rate.values):
    label = f'{value:,.0f}' if value >= 10 else f'{value:.1f}'
    ax.text(value + rate.max() * 0.01, bar.get_y() + bar.get_height() / 2, label,
            va='center', fontsize=10, color=INK)
ax.set_xlim(0, rate.max() * 1.1)
ax.xaxis.grid(True, color=GRID, linewidth=0.8)
ax.set_axisbelow(True)
ax.tick_params(axis='y', length=0)
ax.set_title('Trips per 1,000 residents in an average month of 2023', loc='left', fontsize=13, pad=12)
note(fig, 'Trips that start in each jurisdiction, Jan. to Oct. 2023, per 1,000 residents (2020 Census). '
          'Source: Capital Bikeshare; Census Bureau.')
fig.subplots_adjust(left=0.24, right=0.97, top=0.88, bottom=0.12)
save(fig, 'trips_per_resident_2023.png')

# 2. Monthly trips starting in Falls Church, city stations and with the three nearby
start = pd.read_csv(DATA_DIR / 'fcc_bikeshare_monthly_totals_by_start_station.csv', index_col='month_date')
start.index = pd.PeriodIndex(start.index, freq='M').to_timestamp()
start = start.fillna(0)
city = start[CITY_STATIONS].sum(axis=1)
area = city + start[NEARBY_STATIONS].sum(axis=1)

fig, ax = plt.subplots(figsize=(8, 4.2))
ax.plot(area.index, area.values, color=NEARBY, linewidth=2, label='City stations plus the 3 nearby')
ax.plot(city.index, city.values, color=CITY, linewidth=2, label='The 10 city stations')
for series, color in ((area, NEARBY), (city, CITY)):
    ax.annotate(f'{series.iloc[-1]:,.0f}', (series.index[-1], series.iloc[-1]), xytext=(6, 0),
                textcoords='offset points', va='center', fontsize=10, color=INK)
ax.yaxis.grid(True, color=GRID, linewidth=0.8)
ax.set_axisbelow(True)
ax.set_ylim(0, None)
ax.yaxis.set_major_formatter(StrMethodFormatter('{x:,.0f}'))
ax.xaxis.set_major_locator(mdates.YearLocator())
ax.xaxis.set_major_formatter(mdates.DateFormatter('%Y'))
ax.legend(loc='upper left', frameon=False, fontsize=10)
ax.set_title('Trips started each month in and around Falls Church', loc='left', fontsize=13, pad=12)
note(fig, 'May 2019 to Oct. 2023. Eden Center and Founders Row count only from their current sites (June 2022 and Dec. 2022).\n'
          'Nearby: East Falls Church Metro, West Falls Church Metro, W&OD Trail & Langston Blvd. Source: Capital Bikeshare.')
fig.subplots_adjust(left=0.08, right=0.93, top=0.88, bottom=0.17)
save(fig, 'falls_church_monthly_trips.png')

def months_index(labels):
    return pd.to_datetime([f'{m}-01' for m in labels])


months = [f'2019-{m:02d}' for m in range(6, 11)]
months_23 = [m.replace('2019', '2023') for m in months]
c19, c23 = city[months_index(months)].sum(), city[months_index(months_23)].sum()
a19, a23 = area[months_index(months)].sum(), area[months_index(months_23)].sum()
print(f'\nCity stations, June to Oct.: 2019 {c19:,.0f}, 2023 {c23:,.0f} ({c23 / c19 - 1:+.0%})')
# Eden Center and Founders Row have no trips in the data before their moves, so
# compare the eight stations that were in place in both years
eight = [c for c in CITY_STATIONS if c not in ('eden_center', 'founders_row')]
e19, e23 = start.loc[months_index(months), eight].sum().sum(), start.loc[months_index(months_23), eight].sum().sum()
print(f'The eight stations open in both years: 2019 {e19:,.0f}, 2023 {e23:,.0f} ({e23 / e19 - 1:+.0%})')
moved = start.loc[months_index(months_23), ['eden_center', 'founders_row']].sum().sum()
print(f'Eden Center and Founders Row, June to Oct. 2023: {moved:,.0f}')
print(f'With the nearby three:      2019 {a19:,.0f}, 2023 {a23:,.0f} ({a23 / a19 - 1:+.0%})')
print('Busiest month for the city stations:', city.idxmax().strftime('%b %Y'), f'{city.max():,.0f}')
print('Low point:', city.idxmin().strftime('%b %Y'), f'{city.min():,.0f}')

# 3. Trips started at each station, Jan. to Oct. 2023
y2023 = start.loc['2023-01-01':'2023-10-01'].sum().sort_values()
y2023.index = [NAMES[c] for c in y2023.index]
colors = [NEARBY if name in {NAMES[s] for s in NEARBY_STATIONS} else CITY for name in y2023.index]
share = y2023 / y2023.sum()
print('\nTrips started Jan. to Oct. 2023 (share of the 13 stations)')
print(pd.DataFrame({'trips': y2023.astype(int), 'share': share.round(3)}).iloc[::-1].to_string())
print(f'All 13 stations: {y2023.sum():,.0f}')

fig, ax = plt.subplots(figsize=(8, 5.2))
bars = ax.barh(y2023.index, y2023.values, color=colors, height=0.62)
for bar, value in zip(bars, y2023.values):
    ax.text(value + y2023.max() * 0.01, bar.get_y() + bar.get_height() / 2, f'{value:,.0f}',
            va='center', fontsize=9.5, color=INK)
ax.set_xlim(0, y2023.max() * 1.12)
ax.xaxis.set_major_formatter(StrMethodFormatter('{x:,.0f}'))
ax.xaxis.grid(True, color=GRID, linewidth=0.8)
ax.set_axisbelow(True)
ax.tick_params(axis='y', length=0)
handles = [plt.Rectangle((0, 0), 1, 1, color=CITY), plt.Rectangle((0, 0), 1, 1, color=NEARBY)]
ax.legend(handles, ['City station', 'Nearby station'], loc='lower right', frameon=False, fontsize=10)
ax.set_title('Trips started at each station, Jan. to Oct. 2023', loc='left', fontsize=13, pad=12)
note(fig, 'Source: Capital Bikeshare.')
fig.subplots_adjust(left=0.34, right=0.97, top=0.91, bottom=0.08)
save(fig, 'trips_by_station_2023.png')
