import sqlite3
import pandas as pd

# Task 5, steps 2-3: read the joined data into a DataFrame
with sqlite3.connect("../db/lesson.db") as conn:
    sql = """
    SELECT line_items.line_item_id, line_items.quantity, line_items.product_id,
           products.product_name, products.price
    FROM line_items
    JOIN products ON line_items.product_id = products.product_id
    """
    df = pd.read_sql_query(sql, conn)
conn.close()

print(df.head(5))

# Step 4: add a total column (quantity times price)
df['total'] = df['quantity'] * df['price']
print(df.head(5))

# Step 5: group by product and summarize
summary = df.groupby('product_id').agg({
    'line_item_id': 'count',
    'total': 'sum',
    'product_name': 'first'
})
print(summary.head(5))

# Step 6: sort by product name
summary = summary.sort_values('product_name')

# Step 7: write to CSV in the assignment9 folder
summary.to_csv('order_summary.csv')