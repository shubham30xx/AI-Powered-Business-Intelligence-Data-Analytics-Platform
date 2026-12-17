"""Week-1 exploration: read, inspect, clean and export the dataset (the ETL pipeline automates the same steps)."""
import pandas as pd
df = pd.read_excel("data/superstore.xlsx")
print(df.head()); print(df.info()); print(df.isnull().sum())
df = df.drop_duplicates()
df["Order Date"] = pd.to_datetime(df["Order Date"], errors="coerce")
df = df.dropna(subset=["Order Date"])
df.to_csv("data/cleaned_data.csv", index=False)
print("Data cleaning completed!")
