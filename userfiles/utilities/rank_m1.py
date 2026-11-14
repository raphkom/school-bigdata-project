import ast
import sys
import pandas as pd

# 1. Parse the MapReduce text output line by line
data = []
with open(sys.argv[1], "r", encoding="utf-8") as f:
  for line in f:
    line = line.strip()
    if not line:
      continue

    # Split the line into the bracketed list part and the numerical value at the end
    parts = line.rsplit(None, 1)
    if len(parts) == 2:
      key_str, val_str = parts
      try:
        # Safely evaluate the string representation of the list
        key_list = ast.literal_eval(key_str)
        total_trips = float(val_str)

        # Combine into a single flat row
        row = key_list + [total_trips]
        data.append(row)
      except (ValueError, SyntaxError):
        # Skip malformed lines if any
        continue

# 2. Define the schema columns
columns = [
    "year_month",
    "day_type",
    "orig_desc",
    "dest_desc",
    "orig",
    "dest",
    "total_trips",
]
df = pd.DataFrame(data, columns=columns)

# 3. Sort and get top 10 per group
df = df.sort_values(
    by=["year_month", "day_type", "total_trips", "orig", "dest"],
    ascending=[True, True, False, True, True],
)
df["total_trips"] = df["total_trips"].astype(int)
result = df.groupby(["year_month", "day_type"]).head(10)

# 4. Save to output destination
if len(sys.argv) > 2:
  result.to_csv(sys.argv[2], sep="\t", index=False)
else:
  print(result.to_csv(sep="\t", index=False))