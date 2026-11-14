""" Utility Script to generate fake orders records for SPBuy

This script generates CSV records simulating orders placed on SPBuy
e-commerce platform.

## Usage


```
# python3 utilities/gen_orders.py [num_of_rows] [output_file_path]
```

For example, to run the script generating a CSV file with 100 records and save
it at `data/orders.csv`, the command you should run is

```
# python3 utilities/gen_orders.py 100 data/orders.csv
```

"""

import sys
import pandas as pd
import numpy as np
from datetime import datetime, timedelta


# Probabilities of each column values
payment_methods = ["Credit Card", "PayPal", "Debit Card", "Bank Transfer", "On Arrival"]
p_payment_methods = [0.6, 0.1, 0.2, 0.02, 0.08]

product_categories = ["Home", "Electronics", "Fashion", "Toys", "Books"]
p_categories = [0.2, 0.3, 0.3, 0.15, 0.05]

countries = ["USA", "Canada", "UK", "Germany", "France", "India", "Australia"]
p_countries = [0.3, 0.2, 0.05, 0.05, 0.1, 0.1, 0.2]


col_names = ["order_id", "customer_id", "datetime", 
            "product_category", "product_price", "quantity", 
            "total_amount", "payment_method", "country"]

# Generate sample data
def generate_transaction_history_csv(fhand, num_orders):
    # Create a unique list of customer IDs to simulate a many-to-one relationship
    num_customers = num_orders // 5  # Assume about 1 customer per 5 orders

    order_ids = [f"ORD{str(order_id).zfill(6)}" for order_id in range(1, num_orders + 1)]
    customer_ids = [f"CUST{str(i).zfill(5)}" for i in range(1, num_customers + 1)]

    # order_id & customer_id
    col_order_id = order_ids
    col_customer_id = np.random.choice(customer_ids, num_orders)
    
    # datetime
    start_datetime = datetime(2022, 1, 1, 8, 0, 0)
    time_offsets = np.cumsum(np.random.randint(5, 60, size=num_orders))
    col_datetime = [(start_datetime + timedelta(minutes=int(offset))).strftime("%Y-%m-%d %H:%M:%S") for offset in time_offsets]

    # product_category, product_price, quantity, total_amount
    col_product_category = np.random.choice(product_categories, num_orders, p=p_categories)
    col_product_price = np.random.uniform(10, 500, num_orders).round(decimals=2)
    col_quantity = np.random.randint(1, 5, num_orders)
    col_total_amount = col_product_price * col_quantity

    # payment_method, country
    col_payment_method = np.random.choice(payment_methods, num_orders, p=p_payment_methods)
    col_country = np.random.choice(countries, num_orders, p=p_countries)

    df = pd.DataFrame({
        "order_id": col_order_id,
        "customer_id": col_customer_id,
        "datetime": col_datetime,
        "product_category": col_product_category,
        "product_price": col_product_price,
        "quantity": col_quantity,
        "total_amount": col_total_amount,
        "payment_method": col_payment_method,
        "country": col_country
    })
    df.to_csv(fhand, index=False)

if __name__ == "__main__":
    if len(sys.argv) != 3:
        print("Usage: python3 utilities/gen_orders.py [num_of_rows] [output_file_path]", file=sys.stderr)
        exit()
    
    num_of_rows = int(sys.argv[1])
    output_file_path = sys.argv[2]
    with open(output_file_path, 'w') as fhand:
        generate_transaction_history_csv(fhand, num_of_rows)