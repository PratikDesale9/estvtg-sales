import os
import sqlite3
import pandas as pd

def db_connection(db_path):
    try:
        connection = sqlite3.connect(db_path)
        print(f"Connection Succesful")
        return connection
    except sqlite3.Error as e:
        print(f"Connection Failed: {e}")
        return None

if __name__ == "__main__":
    db_path = os.path.join(os.path.dirname(__file__), "Data Engineer_ETL Assignment.db")
    # DB Connection
    connection = db_connection(db_path)

    # Loading Tables to Dataframe
    cust_df = pd.read_sql_query("SELECT * FROM customers", connection)
    sales_df = pd.read_sql_query("SELECT * FROM sales", connection)
    order_df = pd.read_sql_query("SELECT * FROM orders", connection)
    items_df = pd.read_sql_query("SELECT * FROM items", connection)

    if connection:
        connection.close()

# Filter Customers by Age range 18-35
customers_range1 = cust_df[cust_df['age'].between(18, 35)]

# Align Sales with Customers
sales = sales_df.merge(customers_range1, on='customer_id')

# Align Sales with order itmes
order = order_df.merge(sales, on='sales_id')

# Get Item details
item_details = order.merge(items_df, on='item_id')

# Group by Customer and Items, sum quantities
result = (item_details
.groupby(['customer_id', 'age', 'item_id', 'item_name'], as_index=False)
.agg({'quantity': 'sum'})
)

# Remove itmes with 0 quantity
result = result[result['quantity'] > 0]

# Rename columns
result = result.rename(columns={
    'customer_id': 'Customer',
    'age': 'Age',
    'item_name': 'Item',
    'quantity': 'Quantity'
})

# Remove Decimal values if present
result['Quantity'] = result['Quantity'].astype(int)

# Save result to CSV with required columns and separator
result[['Customer', 'Age', 'Item', 'Quantity']].to_csv('sales_order.csv', sep=';', index=False)

print(result[['Customer', 'Age', 'Item', 'Quantity']])
print("Result saved to sales_order.csv file")

print(result[['Customer', 'Age', 'Item', 'Quantity']])