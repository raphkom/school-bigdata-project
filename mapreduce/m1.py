# m1_bus_corridors.py
import csv
from mrjob.job import MRJob
from mrjob.step import MRStep

class M1BusCorridors(MRJob):

    def steps(self):
        return [
            MRStep(
                mapper_init=self.mapper_init,
                mapper=self.mapper_agg,
                reducer=self.reducer_agg
            ),
            MRStep(
                mapper=self.mapper_sort,
                reducer=self.reducer_top10
            )
        ]

    # --- STEP 1: Aggregate total trips per corridor ---
    def mapper_init(self):
        self.stops = {}
        with open('bus_stops.csv', 'r', encoding='utf-8-sig') as f:
            for row in csv.DictReader(f):
                self.stops[row['bus_stop_id']] = row['description']

    def mapper_agg(self, _, line):
        cols = line.split(',')
        if cols[0] == 'year_month': return # Skip header
        year_month, day_type, hour, orig, dest, trips = cols[0], cols[1], int(cols[2]), cols[3], cols[4], int(cols[5])
        orig_desc = self.stops.get(orig, f"Unmatched:{orig}")
        dest_desc = self.stops.get(dest, f"Unmatched:{dest}")
        # Key includes stop IDs to break ranking ties as per brief
        yield (year_month, day_type, orig_desc, dest_desc, orig, dest), trips

    def reducer_agg(self, key, values):
        yield key, sum(values)

    # --- STEP 2: Sort and limit to Top 10 per group ---
    def mapper_sort(self, key, total_trips):
        # Unpack key from Step 1: (year_month, day_type, orig_desc, dest_desc, orig, dest)
        year_month, day_type, orig_desc, dest_desc, orig, dest = key
        # Re-key by group (year_month, day_type) so all corridors for a period go to the same reducer
        yield (year_month, day_type), (total_trips, orig_desc, dest_desc, orig, dest)

    def reducer_top10(self, group_key, values):
        year_month, day_type = group_key
        
        # Convert generator to list: items are (total_trips, orig_desc, dest_desc, orig, dest)
        items = list(values)
        
        # Sort by:
        # 1. Total trips descending (-x[0])
        # 2. Origin stop ID ascending (x[3])
        # 3. Destination stop ID ascending (x[4])
        items.sort(key=lambda x: (-x[0], x[3], x[4]))
        
        # Keep only the top 10
        for item in items[:10]:
            total_trips, orig_desc, dest_desc, orig, dest = item
            final_key = (year_month, day_type, orig_desc, dest_desc, orig, dest)
            yield final_key, total_trips

if __name__ == '__main__':
    M1BusCorridors.run()