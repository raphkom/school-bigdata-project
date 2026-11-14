# m2_rainfall_daily.py
from mrjob.job import MRJob

class M2Rainfall(MRJob):
    def mapper(self, _, line):
        cols = line.split(',')
        if cols[0] == 'station_id': return
        station = cols[0]
        date = cols[1].split('T')[0] # Extract YYYY-MM-DD from observed_at
        rain = float(cols[2])
        yield (station, date), (rain, 1)

    def reducer(self, key, values):
        total_rain = 0.0
        count = 0
        for r, c in values:
            total_rain += r
            count += c
        coverage = count / 288.0
        status = 'eligible' if coverage >= 0.9 else 'partial'
        yield (status, key[0], key[1]), (total_rain, count, coverage)

if __name__ == '__main__':
    M2Rainfall.run()