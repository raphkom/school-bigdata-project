# m2_rainfall_daily.py
from mrjob.job import MRJob
from mrjob.step import MRStep

class M2Rainfall(MRJob):

    def steps(self):
        return [
            MRStep(
                mapper=self.mapper_parse,
                reducer=self.reducer_daily_agg
            ),
            MRStep(
                mapper=self.mapper_sort_top10,
                reducer=self.reducer_top10
            )
        ]

    # --- STEP 1: Aggregate rainfall and compute coverage per station-date ---
    def mapper_parse(self, _, line):
        cols = line.split(',')
        if cols[0] == 'station_id': return
        station = cols[0]
        date = cols[1].split('T')[0] # Extract YYYY-MM-DD
        try:
            rain = float(cols[2])
        except ValueError:
            return
        yield (station, date), (rain, 1)

    def reducer_daily_agg(self, key, values):
        station, date = key
        total_rain = 0.0
        count = 0
        for r, c in values:
            total_rain += r
            count += c
        coverage = count / 288.0
        status = 'eligible' if coverage >= 0.9 else 'partial'
        
        # Emit with a dummy constant key so Step 1 results can be evaluated together if needed,
        # or pass station metadata through.
        yield None, (status, station, date, total_rain, count, coverage)

    # --- STEP 2: Filter eligible, sort by rainfall descending, and keep top 10 ---
    def mapper_sort_top10(self, _, record):
        status, station, date, total_rain, count, coverage = record
        # Only process eligible station-days for the top 10 ranking
        if status == 'eligible':
            yield 'top_10', (total_rain, station, date, count, coverage, status)

    def reducer_top10(self, _, values):
        items = list(values)
        
        # Sort by total_rain descending (-x[0])
        items.sort(key=lambda x: -x[0])
        
        # Keep only the top 10 overall eligible station-days
        for item in items[:10]:
            total_rain, station, date, count, coverage, status = item
            final_key = (status, station, date)
            final_val = (round(total_rain, 1), count, coverage)
            yield final_key, final_val

if __name__ == '__main__':
    M2Rainfall.run()