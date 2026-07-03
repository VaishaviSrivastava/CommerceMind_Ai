import pandas as pd

# Change the path if your file is elsewhere
FILE_PATH = "flipkart_data/flipkart_com-ecommerce_sample.csv"

# Read dataset
df = pd.read_csv(FILE_PATH)

# Remove duplicate products
df.drop_duplicates(subset=["pid"], inplace=True)

# Remove rows with missing important fields
df.dropna(
    subset=[
        "product_name",
        "product_category_tree",
        "brand",
        "image",
        "description",
        "product_specifications"
    ],
    inplace=True
)

# Remove rows where both prices are missing
df = df[
    ~(df["retail_price"].isna() &
      df["discounted_price"].isna())
]

# Create final price
df["price"] = df["discounted_price"].fillna(
    df["retail_price"]
)
INVALID_BRANDS = {
    "Black",
    "White",
    "Pink",
    "Blue",
    "Green",
    "Red",
    "Slim",
    "Regular",
    "Small",
    "Medium",
    "Large"
}
df = df[~df["brand"].isin(INVALID_BRANDS)]
import ast

def has_three_levels(category_tree):
    try:
        tree = ast.literal_eval(category_tree)

        if not tree:
            return False

        levels = [x.strip() for x in tree[0].split(">>")]

        return len(levels) >= 3

    except Exception:
        return False


# Keep only products having at least
# Category -> Department -> Subcategory
df = df[df["product_category_tree"].apply(has_three_levels)]

print(f"After removing incomplete category hierarchy: {len(df)}")
print(f"Remaining Products: {len(df)}")

# ----------------------------------------
# Save cleaned dataset
# ----------------------------------------

OUTPUT_FILE = "src/scripts/catalog/clean_products.csv"

df.to_csv(
    OUTPUT_FILE,
    index=False
)

print(f"\nClean dataset saved to: {OUTPUT_FILE}")
