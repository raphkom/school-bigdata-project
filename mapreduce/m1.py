# m1_bus_corridors.py
import csv
from mrjob.job import MRJob

class M1BusCorridors(MRJob):
    def mapper_init(self):
        self.stops = {}
        with open('bus_stops.csv', 'r', encoding='utf-8-sig') as f:
            for row in csv.DictReader(f):
                self.stops[row['bus_stop_id']] = row['description']

    def mapper(self, _, line):
        cols = line.split(',')
        if cols[0] == 'year_month': return # Skip header
        year_month, day_type, hour, orig, dest, trips = cols[0], cols[1], int(cols[2]), cols[3], cols[4], int(cols[5])
        orig_desc = self.stops.get(orig, f"Unmatched:{orig}")
        dest_desc = self.stops.get(dest, f"Unmatched:{dest}")
        # Key includes stop IDs to break ranking ties as per brief
        yield (year_month, day_type, orig_desc, dest_desc, orig, dest), trips

    def reducer(self, key, values):
        yield key, sum(values)

if __name__ == '__main__':
    M1BusCorridors.run()