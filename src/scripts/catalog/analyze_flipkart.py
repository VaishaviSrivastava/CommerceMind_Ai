import pandas as pd

# Change the path if your file is elsewhere
FILE_PATH = "flipkart_data/flipkart_com-ecommerce_sample.csv"

# Read dataset
df = pd.read_csv(FILE_PATH)

print("=" * 60)
print("DATASET INFORMATION")
print("=" * 60)

print("\nRows:", len(df))
print("Columns:", len(df.columns))

print("\nColumn Names:")
print(df.columns.tolist())

print("\nMissing Values:")
print(df.isnull().sum())

print("\nFirst 5 Rows:")
print(df.head())

print("\nCategory Tree Examples:")
print(df["product_category_tree"].head())

print("\nBrands:")
print(df["brand"].value_counts().head(20))

print("\nRatings:")
print(df["overall_rating"].value_counts().head())

print("\nRetail Price Statistics:")
print(df["retail_price"].describe())

print("\nDiscounted Price Statistics:")
print(df["discounted_price"].describe())