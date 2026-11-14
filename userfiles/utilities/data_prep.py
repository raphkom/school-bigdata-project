import glob
import os
import pandas as pd

RAW_DIR = '../../CA1_Datasets/raw'
OUT_DIR = '../../CA1_Datasets/canonical'
os.makedirs(OUT_DIR, exist_ok=True)
quarantine = []

# --- 1. Clean & Concatenate 3 Months of Bus OD ---
od_files = glob.glob(f'{RAW_DIR}/origin_destination_bus_2026*.csv')
bus_od = pd.concat((pd.read_csv(f) for f in od_files), ignore_index=True)

# Validate keys and non-negative trips
od_keys = ['YEAR_MONTH', 'DAY_TYPE', 'TIME_PER_HOUR', 'ORIGIN_PT_CODE', 'DESTINATION_PT_CODE']
valid_od = bus_od.dropna(subset=od_keys + ['TOTAL_TRIPS'])
valid_od = valid_od[valid_od['TOTAL_TRIPS'] >= 0]

# Appendix A: Reject invalid hours (must be 0-23)
valid_od = valid_od[valid_od['TIME_PER_HOUR'].between(0, 23)]

# Appendix A: Investigate duplicated OD keys instead of summing accidental repeated file imports
valid_od = valid_od.drop_duplicates(subset=od_keys, keep='last')

# Capture rejected Bus OD rows with specific reasons
invalid_od = bus_od[~bus_od.index.isin(valid_od.index)]
for _, r in invalid_od.iterrows():
    if any(pd.isna(r[k]) for k in od_keys):
        quarantine.append({'file': 'bus_od', 'reason': 'missing_key', 'row': str(r.to_dict())})
    elif not (0 <= r['TIME_PER_HOUR'] <= 23):
        quarantine.append({'file': 'bus_od', 'reason': 'invalid_hour', 'row': str(r.to_dict())})
    elif r['TOTAL_TRIPS'] < 0:
        quarantine.append({'file': 'bus_od', 'reason': 'negative_trips', 'row': str(r.to_dict())})
    else:
        quarantine.append({'file': 'bus_od', 'reason': 'duplicate_or_other', 'row': str(r.to_dict())})

# Map to Appendix A canonical schema
valid_od = valid_od.rename(
    columns={
        'YEAR_MONTH': 'year_month',
        'DAY_TYPE': 'day_type',
        'TIME_PER_HOUR': 'hour',
        'ORIGIN_PT_CODE': 'origin_stop_id',
        'DESTINATION_PT_CODE': 'destination_stop_id',
        'TOTAL_TRIPS': 'total_trips',
    }
)
valid_od.to_csv(f'{OUT_DIR}/bus_od.csv', index=False)

# --- 2. Clean Bus Stops ---
raw_stops = pd.read_csv(f'{RAW_DIR}/bus_stops.csv')
bus_stops = raw_stops.dropna(subset=['BusStopCode', 'Description'])
invalid_stops = raw_stops[~raw_stops.index.isin(bus_stops.index)]
for _, r in invalid_stops.iterrows():
    quarantine.append({'file': 'bus_stops', 'reason': 'missing_key', 'row': str(r.to_dict())})

bus_stops = bus_stops.rename(
    columns={
        'BusStopCode': 'bus_stop_id',
        'Description': 'description',
        'RoadName': 'road_name',
        'Latitude': 'latitude',
        'Longitude': 'longitude',
    }
)
bus_stops.to_csv(f'{OUT_DIR}/bus_stops.csv', index=False)

# --- 3. Clean Rainfall (3 Months) ---
rain = pd.read_csv(f'{RAW_DIR}/rainfall_20260801_20261031.csv')
rain['rainfall_mm'] = pd.to_numeric(rain['rainfall_mm'], errors='coerce')
valid_rain = rain.dropna(subset=['timestamp', 'station_id', 'rainfall_mm'])
valid_rain = valid_rain[valid_rain['rainfall_mm'] >= 0]

# Appendix A: Exact repeat observations from polling are duplicates. Retain latest source update.
valid_rain = valid_rain.drop_duplicates(subset=['timestamp', 'station_id'], keep='last')

# Capture rejected Rainfall rows with specific reasons
invalid_rain = rain[~rain.index.isin(valid_rain.index)]
for _, r in invalid_rain.iterrows():
    if pd.isna(r['timestamp']) or pd.isna(r['station_id']):
        quarantine.append({'file': 'rainfall', 'reason': 'missing_key', 'row': str(r.to_dict())})
    elif r['rainfall_mm'] < 0:
        quarantine.append({'file': 'rainfall', 'reason': 'negative_rainfall', 'row': str(r.to_dict())})
    else:
        quarantine.append({'file': 'rainfall', 'reason': 'unparseable_numeric_or_duplicate', 'row': str(r.to_dict())})

# Map to Appendix A canonical schema
valid_rain = valid_rain.rename(
    columns={
        'timestamp': 'observed_at',
        'station_id': 'station_id',
        'rainfall_mm': 'rainfall_mm',
    }
)
# Appendix A: Preserve source_updated_at and retrieved_at for provenance
valid_rain['source_updated_at'] = valid_rain['observed_at']
valid_rain['retrieved_at'] = pd.Timestamp.now()
valid_rain[['station_id', 'observed_at', 'rainfall_mm', 'source_updated_at', 'retrieved_at']].to_csv(f'{OUT_DIR}/rainfall.csv', index=False)

# --- 4. Clean Carpark (3 Months) ---
carpark = pd.read_csv(f'{RAW_DIR}/carpark_20260801_20261031.csv')
carpark['lots_available'] = pd.to_numeric(carpark['lots_available'], errors='coerce')
carpark['total_lots'] = pd.to_numeric(carpark['total_lots'], errors='coerce')

# Validate per Appendix A: total_lots > 0 and 0 <= lots_available <= total_lots
valid_carpark = carpark.dropna(subset=['snapshot_time', 'carpark_number', 'lot_type'])
valid_carpark = valid_carpark[
    (valid_carpark['total_lots'] > 0)
    & (valid_carpark['lots_available'] >= 0)
    & (valid_carpark['lots_available'] <= valid_carpark['total_lots'])
]

# Appendix A: For parking conflicts at the same carpark/lot type/source time, retain the latest retrieval.
valid_carpark = valid_carpark.drop_duplicates(subset=['snapshot_time', 'carpark_number', 'lot_type'], keep='last')

# Capture rejected Carpark rows with specific reasons
invalid_carpark = carpark[~carpark.index.isin(valid_carpark.index)]
for _, r in invalid_carpark.iterrows():
    if pd.isna(r['snapshot_time']) or pd.isna(r['carpark_number']) or pd.isna(r['lot_type']):
        quarantine.append({'file': 'carpark', 'reason': 'missing_key', 'row': str(r.to_dict())})
    elif r['total_lots'] <= 0 or r['lots_available'] < 0 or r['lots_available'] > r['total_lots']:
        quarantine.append({'file': 'carpark', 'reason': 'invalid_capacity', 'row': str(r.to_dict())})
    else:
        quarantine.append({'file': 'carpark', 'reason': 'unparseable_numeric_or_duplicate', 'row': str(r.to_dict())})

# Map to Appendix A canonical schema
valid_carpark = valid_carpark.rename(
    columns={
        'snapshot_time': 'observed_at',
        'carpark_number': 'carpark_id',
        'lot_type': 'lot_type',
        'total_lots': 'total_lots',
        'lots_available': 'lots_available',
    }
)
# Appendix A: Record API response timestamp and request timestamp separately
valid_carpark['response_at'] = valid_carpark['update_datetime']
valid_carpark['retrieved_at'] = pd.Timestamp.now()
valid_carpark[['carpark_id', 'lot_type', 'observed_at', 'total_lots', 'lots_available', 'response_at', 'retrieved_at']].to_csv(f'{OUT_DIR}/carpark.csv', index=False)

# --- 5. Save Quarantine ---
quarantine_df = pd.DataFrame(quarantine)
quarantine_df.to_csv(f'{OUT_DIR}/quarantine.csv', index=False)

# --- 6. Final Summary for Data Provenance ---
print('\n' + '='*60)
print('DATA SUMMARY')
print('='*60)

print(f"\n[Bus OD]")
print(f"  Total Input Rows:  {len(bus_od):,}")
print(f"  Accepted Rows:     {len(valid_od):,}")
print(f"  Excluded Rows:     {len(invalid_od):,}")

print(f"\n[Bus Stops]")
print(f"  Total Input Rows:  {len(raw_stops):,}")
print(f"  Accepted Rows:     {len(bus_stops):,}")
print(f"  Excluded Rows:     {len(invalid_stops):,}")

print(f"\n[Rainfall]")
print(f"  Total Input Rows:  {len(rain):,}")
print(f"  Accepted Rows:     {len(valid_rain):,}")
print(f"  Excluded Rows:     {len(invalid_rain):,}")

print(f"\n[Carpark]")
print(f"  Total Input Rows:  {len(carpark):,}")
print(f"  Accepted Rows:     {len(valid_carpark):,}")
print(f"  Excluded Rows:     {len(invalid_carpark):,}")

print('\n' + '='*60)