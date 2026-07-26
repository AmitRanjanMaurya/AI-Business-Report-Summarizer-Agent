import pandas as pd
from sqlalchemy import create_engine
import os
from dotenv import load_dotenv

load_dotenv()
engine = create_engine(os.getenv("DATABASE_URL"))

df = pd.read_csv(r"C:\Users\amitr\ai-report-summarizer-agent\data\Sample - Superstore.csv", encoding="latin1")
# Kaggle dataset ke column names apne format me rename karo
df = df.rename(columns={
    "Order Date": "order_date",
    "Category": "category",
    "Region": "region",
    "Sales": "sales",
    "Quantity": "quantity",
    "Profit": "profit"
})

df["order_date"] = pd.to_datetime(df["order_date"])

# purani table replace karo naye data se
df.to_sql("sales_data", engine, if_exists="replace", index=False)

print("Done, table replaced with real Kaggle data")
print(df[["sales", "profit", "quantity"]].describe())