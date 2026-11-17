import csv
from mrjob.job import MRJob

class M4RainfallImpact(MRJob):
    def mapper_init(self):
        self.stop_to_station = {}
        with open('bus_stop_station_map.csv', 'r', encoding='utf-8-sig') as f:
            for row in csv.DictReader(f):
                self.stop_to_station[row['bus_stop_id']] = row['station_id']
        
        self.monthly_rain = {}
        with open('monthly_rainfall_by_station.csv', 'r', encoding='utf-8-sig') as f:
            for row in csv.DictReader(f):
                # Key is now (station_id, year_month, hour)
                key = (row['station_id'], row['year_month'], int(row['hour']))
                self.monthly_rain[key] = float(row['rainfall_mm'])

    def mapper(self, _, line):
        cols = line.split(',')
        if cols[0] == 'year_month': return
        
        year_month = cols[0]  # e.g., "2026-08"
        day_type = cols[1]
        hour = int(cols[2])
        origin = cols[4]
        dest = cols[5]
        trips = int(cols[6])
        
        station = self.stop_to_station.get(origin)
        if not station:
            return
        
        # FIX: Look up monthly average rainfall, not daily
        rain = self.monthly_rain.get((station, year_month, hour), 0.0)
        
        if rain == 0:
            bucket = 'dry'
        elif rain < 2.5:
            bucket = 'light'
        else:
            bucket = 'heavy'
        
        yield (bucket, hour, day_type), (trips, 1)

    def reducer(self, key, values):
        total_trips = 0
        corridor_count = 0
        
        for t, c in values:
            total_trips += t
            corridor_count += c
            
        avg_trips = round(total_trips / corridor_count, 2) if corridor_count > 0 else 0.0
        
        yield key, [total_trips, corridor_count, avg_trips]

if __name__ == '__main__':
    M4RainfallImpact.run()