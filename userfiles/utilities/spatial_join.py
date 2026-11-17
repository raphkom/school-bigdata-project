import pandas as pd
from math import radians, cos, sin, asin, sqrt

def haversine(lon1, lat1, lon2, lat2):
    lon1, lat1, lon2, lat2 = map(radians, [lon1, lat1, lon2, lat2])
    return 2 * 6371000 * asin(sqrt(sin((lat2-lat1)/2)**2 + cos(lat1)*cos(lat2)*sin((lon2-lon1)/2)**2))

bus_stops = pd.read_csv('../datasets/raw/bus_stops.csv')
rainfall = pd.read_csv('../datasets/raw/rainfall_20260801_20261031.csv')

bus_stops = bus_stops.dropna(subset=['BusStopCode', 'Latitude', 'Longitude'])
bus_stops = bus_stops[(bus_stops['Latitude'] != 0) & (bus_stops['Longitude'] != 0)]

stations = rainfall[['station_id', 'station_name', 'latitude', 'longitude']].dropna()
stations = stations[(stations['latitude'] != 0) & (stations['longitude'] != 0)]
stations = stations.drop_duplicates('station_id')

mapping = []
for _, stop in bus_stops.iterrows():
    dists = stations.apply(lambda s: haversine(stop['Longitude'], stop['Latitude'], s['longitude'], s['latitude']), axis=1)
    min_idx = dists.idxmin()
    if dists[min_idx] <= 3000:
        mapping.append({
            'bus_stop_id': stop['BusStopCode'],
            'station_id': stations.loc[min_idx, 'station_id'],
            'distance_m': round(dists[min_idx], 2)
        })

pd.DataFrame(mapping).to_csv('../datasets/canonical/bus_stop_station_map.csv', index=False)

# FIX: Aggregate to MONTHLY averages by hour (not daily)
rainfall['timestamp'] = pd.to_datetime(rainfall['timestamp'])
rainfall['hour'] = rainfall['timestamp'].dt.hour
rainfall['year_month'] = rainfall['timestamp'].dt.strftime('%Y-%m')

# Average rainfall per station per month per hour
monthly_rain = rainfall.groupby(['station_id', 'year_month', 'hour'])['rainfall_mm'].mean().reset_index()
monthly_rain.to_csv('../datasets/canonical/monthly_rainfall_by_station.csv', index=False)

print(f"Created bus_stop_station_map.csv with {len(mapping)} stops")
print(f"Created monthly_rainfall_by_station.csv with {len(monthly_rain)} records")