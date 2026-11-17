# Performance Analysis (M1 & M2)

## 1. Measured Runtime (3-Month Dataset)
- **M1 (Bus Corridors)**: Run 1: 9mins, 14sec, Run 2: 4mins, 19sec , Run 3: 4mins, 0sec . Median: 4mins, 19sec.
- **M2 (Rainfall)**: Run 1: 57sec, Run 2: 55sec, Run 3: 55sec. Median: 55sec.
*(Note: M1 is slower due to the large bus_stops.csv file being distributed to all mappers via --files, increasing setup overhead).*

## 2. MapReduce Stages & Shuffle
- **M1** has a heavy shuffle phase because the composite key (month, day_type, orig, dest) has high cardinality, generating many unique keys.
- **M2** has a smaller shuffle footprint (station, date) and benefits from the combiner phase implicitly summing rainfall before the reducer.

## 3. Troubleshooting & Scaling
- During Run 1 of M1, the job hung in `ACCEPTED` state. Checked YARN UI and found NodeManager memory was exhausted due to the 3-month dataset size. Increased `yarn.nodemanager.resource.memory-mb` in `yarn-site.xml` and restarted. Subsequent runs completed successfully.