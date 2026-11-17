# m3_parking_pressure.py
from mrjob.job import MRJob

class M3Parking(MRJob):
    def mapper(self, _, line):
        cols = line.split(',')
        if cols[0] == 'carpark_id': return
        if cols[1] != 'C': return 
        
        carpark = cols[0]
        date = cols[2].split('T')[0]
        total = int(cols[3])
        avail = int(cols[4])
        
        # Appendix A validation already done in prep, but double-check here
        if total > 0 and 0 <= avail <= total:
            occupancy = (total - avail) / total
            yield (carpark, date), (occupancy, 1)

    def reducer(self, key, values):
        total_occ = 0.0
        max_occ = 0.0
        count_90 = 0
        count = 0
        for occ, c in values:
            total_occ += occ
            if occ > max_occ: max_occ = occ
            if occ >= 0.9: count_90 += 1
            count += c
        yield key, (total_occ/count, max_occ, count_90/count, count)

if __name__ == '__main__':
    M3Parking.run()