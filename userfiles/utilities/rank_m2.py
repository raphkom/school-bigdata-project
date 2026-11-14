import ast
import sys
import pandas as pd

data = []
with open(sys.argv[1], "r", encoding="utf-8") as f:
  for line in f:
    line = line.strip()
    if not line:
      continue

    # Split the mrjob output line into the key part and value part
    parts = line.split("\t", 1)
    if len(parts) == 2:
      try:
        key_list = ast.literal_eval(parts[0])  # [status, station_id, date]
        val_list = ast.literal_eval(parts[1])  # [total_rain, count, coverage]

        # Flatten into a single row
        row = key_list + val_list
        data.append(row)
      except (ValueError, SyntaxError):
        continue

columns = ["status", "station_id", "date", "total_rain", "count", "coverage"]
df = pd.DataFrame(data, columns=columns)

eligible = df[df["status"] == "eligible"].copy()
eligible["total_rain"] = eligible["total_rain"].round(1)
eligible = eligible.sort_values(by="total_rain", ascending=False).head(10)
eligible.to_csv(sys.argv[2], sep="\t", index=False)