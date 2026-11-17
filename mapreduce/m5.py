import csv
from mrjob.job import MRJob
from mrjob.step import MRStep

class M5VulnerableCorridors(MRJob):

    def steps(self):
        return [
            MRStep(
                mapper_init=self.mapper_init,
                mapper=self.mapper_parse,
                reducer=self.reducer_corridor_stats
            ),
            MRStep(
                mapper=self.mapper_sort_top20,
                reducer=self.reducer_top20
            )
        ]

    # --- STEP 1: Compute stats per corridor and filter valid ones ---
    def mapper_init(self):
        self.stop_to_station = {}
        with open('bus_stop_station_map.csv', 'r', encoding='utf-8-sig') as f:
            for row in csv.DictReader(f):
                self.stop_to_station[row['bus_stop_id']] = row['station_id']
        
        self.monthly_rain = {}
        with open('monthly_rainfall_by_station.csv', 'r', encoding='utf-8-sig') as f:
            for row in csv.DictReader(f):
                key = (row['station_id'], row['year_month'], int(row['hour']))
                self.monthly_rain[key] = float(row['rainfall_mm'])

    def mapper_parse(self, _, line):
        cols = line.split(',')
        if cols[0] == 'year_month': return
        
        year_month = cols[0]
        hour = int(cols[2])
        origin = cols[4]
        dest = cols[5]
        trips = int(cols[6])
        
        station = self.stop_to_station.get(origin)
        if not station:
            return
        
        rain = self.monthly_rain.get((station, year_month, hour), 0.0)
        
        # Strictly isolate dry vs heavy; skip light rain
        if rain == 0:
            bucket = 'dry'
        elif rain >= 2.5:
            bucket = 'heavy'
        else:
            return
        
        # Key is the individual corridor, value is bucket and trips
        yield (origin, dest), (bucket, trips)

    def reducer_corridor_stats(self, key, values):
        dry_trips = 0
        dry_count = 0
        heavy_trips = 0
        heavy_count = 0
        
        for bucket, trips in values:
            if bucket == 'dry':
                dry_trips += trips
                dry_count += 1
            elif bucket == 'heavy':
                heavy_trips += trips
                heavy_count += 1
        
        total = dry_count + heavy_count
        if total < 10 or dry_count == 0 or heavy_count == 0:
            return
        
        avg_dry = dry_trips / dry_count
        avg_heavy = heavy_trips / heavy_count
        
        if avg_dry > 0:
            drop_ratio = (avg_dry - avg_heavy) / avg_dry
            if drop_ratio >= 0.2:
                origin, dest = key
                yield 'top_20', (drop_ratio, origin, dest, avg_dry, avg_heavy, dry_count, heavy_count)

    # --- STEP 2: Sort by drop ratio descending and retain top 20 ---
    def mapper_sort_top20(self, key, values):
        yield key, values

    def reducer_top20(self, _, values):
        items = list(values)
        items.sort(key=lambda x: -x[0])
        
        for item in items[:20]:
            drop_ratio, origin, dest, avg_dry, avg_heavy, dry_count, heavy_count = item
            final_key = (origin, dest)
            final_val = (avg_dry, avg_heavy, drop_ratio, dry_count, heavy_count)
            yield final_key, final_val

if __name__ == '__main__':
    M5VulnerableCorridors.run()