# MapReduce Logic Diagrams

## M1: Busiest Directed Bus Corridors
```mermaid
flowchart TD
    subgraph Step1 ["Step 1: Aggregate Total Trips per Corridor"]
        A[bus_stops.csv] --> B[mapper_init: Load bus_stops into self.stops dict]
        C[Input Data / bus_od.csv] --> D[mapper_agg: Parse line]
        B --> D
        D --> E{Is header row?}
        E -->|Yes| F[Skip row]
        E -->|No| G[Extract year_month, day_type, hour, orig, dest, trips]
        G --> H[Lookup orig_desc & dest_desc in self.stops]
        H --> I{Stop found?}
        I -->|No| J[Use 'Unmatched:ID' fallback]
        I -->|Yes| K[Use actual description]
        J --> L["Yield Key: (year_month, day_type, orig_desc, dest_desc, orig, dest) -> Value: trips"]
        K --> L
        L --> M[Shuffle & Group by Composite Key]
        M --> N[reducer_agg: sum values for each corridor]
    end

    subgraph Step2 ["Step 2: Sort and Limit to Top 10"]
        N --> O["mapper_sort: Re-key by group (year_month, day_type)"]
        O --> P[Shuffle & Group by Group Key]
        P --> Q[reducer_top10: Convert values to list]
        Q --> R["Sort by total_trips DESC, orig ASC, dest ASC"]
        R --> S[Slice top 10 items per group]
        S --> T["Final Output: Top 10 corridors per period"]
    end
```
## M2: Rainfall by Station and Day
```mermaid
flowchart TD
    subgraph Step1 ["Step 1: Aggregate rainfall and coverage per station-date"]
        A["Input Data / rainfall.csv"] --> B["mapper_parse: Parse line"]
        B --> C{"Is header row?"}
        C -->|Yes| D["Skip row"]
        C -->|No| E["Extract station and date via .split 'T' 0"]
        E --> F["Cast rainfall to float"]
        F --> G{"Value valid?"}
        G -->|No| H["Skip row / exception"]
        G -->|Yes| I["Yield Key: (station, date) -> Value: (rain, 1)"]
        I --> J["Shuffle & Group by (station, date)"]
        J --> K["reducer_daily_agg: Accumulate total_rain and count"]
        K --> L["Compute coverage = count / 288.0"]
        L --> M{"coverage >= 0.9?"}
        M -->|Yes| N["status = 'eligible'"]
        M -->|No| O["status = 'partial'"]
        N --> P["Yield Key: None -> Value: (status, station, date, total_rain, count, coverage)"]
        O --> P
    end

    subgraph Step2 ["Step 2: Filter eligible, sort, and keep top 10"]
        P --> Q["mapper_sort_top10: Unpack record"]
        Q --> R{"status == 'eligible'?"}
        R -->|No| S["Skip record"]
        R -->|Yes| T["Yield Key: 'top_10' -> Value: (total_rain, station, date, count, coverage, status)"]
        T --> U["Shuffle & Group by 'top_10'"]
        U --> V["reducer_top10: Convert values to list"]
        V --> W["Sort by total_rain DESC (-x[0])"]
        W --> X["Slice top 10 items overall"]
        X --> Y["Final Output: Top 10 eligible station-days"]
    end
```

## M3: Parking Pressure by Carpark and Day
```mermaid
graph TD
    A[carpark.csv] --> B[mapper: Parse line]
    B --> C{Skip header?}
    C -->|Yes| D[Skip row]
    C -->|No| E{lot_type == 'C'?}
    E -->|No| F[Skip row]
    E -->|Yes| G[Extract carpark, date via .split 'T' 0, total_lots, lots_available]
    G --> H{Validate: total > 0 AND 0 <= avail <= total?}
    H -->|No| I[Skip row]
    H -->|Yes| J[Compute occupancy = total - avail / total]
    J --> K[Yield: carpark, date → occupancy, 1]
    K --> L[Shuffle: Group by carpark + date]
    L --> M[reducer: Accumulate total_occ, max_occ, count_90, count]
    M --> N{occ >= 0.9?}
    N -->|Yes| O[Increment count_90]
    N -->|No| P[Ignore for count_90]
    O --> Q[Compute mean_occ = total_occ / count]
    P --> Q
    Q --> R[Compute frac_90 = count_90 / count]
    R --> S[Yield: carpark, date → mean_occ, max_occ, frac_90, count]
```

## M4: Rainfall Intensity and Hourly Bus Demand (Self-Generated)
```mermaid
graph TD
    A["bus_od.csv"] --> B["mapper_init: Load bus_stop_station_map and monthly_rainfall_by_station into dicts"]
    B --> C["mapper: Parse line"]
    C --> D{"Is header row?"}
    D -->|Yes| E["Skip row"]
    D -->|No| F["Extract year_month, day_type, hour, origin, trips"]
    F --> G{"Lookup origin in stop_to_station"}
    G -->|Not found| H["Skip row"]
    G -->|Found| I["Lookup (station, year_month, hour) in monthly_rain"]
    I --> J{"rain == 0?"}
    J -->|Yes| K1["bucket = 'dry'"]
    J -->|No| K2{"rain < 5?"}
    K2 -->|Yes| K2_res["bucket = 'light'"]
    K2 -->|No| K3["bucket = 'heavy'"]
    K1 --> L["Yield Key: (bucket, hour, day_type) -> Value: (trips, 1)"]
    K2_res --> L
    K3 --> L
    L --> M["Shuffle: Group all values by (bucket, hour, day_type)"]
    M --> N["reducer: Initialize total_trips = 0, corridor_count = 0"]
    N --> O["Iterate values: accumulate total_trips and corridor_count"]
    O --> P["Calculate avg_trips = total_trips / corridor_count"]
    P --> Q["Yield key -> [total_trips, corridor_count, avg_trips]"]
```

## M5: Bus Stop Day-Type Elasticity (Self-Generated)
```mermaid
flowchart TD
    subgraph Step1 ["Step 1: Compute Corridor Statistics"]
        M1["Mapper Init"] -->|Load Lookup Files| L1[(bus_stop_station_map.csv <br/> monthly_rainfall_by_station.csv)]
        D["Input Data (OD Trips)"] --> M2["Mapper Parse"]
        L1 --> M2
        
        M2 -->|Filter & Bucket| B{"Rainfall Condition?"}
        B -->|rain == 0| BD["Bucket: 'dry'"]
        B -->|rain >= 5| BH["Bucket: 'heavy'"]
        B -->|0 < rain < 5| SKIP["Skip (Light Rain)"]
        
        BD --> Y1["Yield: (origin, dest), ('dry', trips)"]
        BH --> Y2["Yield: (origin, dest), ('heavy', trips)"]
        
        Y1 & Y2 --> R1["Reducer: Corridor Stats"]
        R1 -->|Aggregate Trips & Counts| COND{"Valid & <br/> Drop Ratio >= 0.2?"}
        COND -->|Yes| Y3["Yield: 'top_20', (drop_ratio, origin, dest, ...)"]
        COND -->|No| DROP["Filter Out"]
    end

    subgraph Step2 ["Step 2: Global Top 20 Ranking"]
        Y3 --> M3["Mapper Sort Top 20"]
        M3 --> R2["Reducer Top 20"]
        R2 -->|Sort Descending by Drop Ratio| SLICE["Take Top 20 Items"]
        SLICE --> OUT["Final Yield: (origin, dest), (avg_dry, avg_heavy, drop_ratio, ...)"]
    end
```