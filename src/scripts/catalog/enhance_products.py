import pandas as pd

from category_parser import parse_category_tree
from specification_parser import parse_specifications
from image_parser import parse_images

from rating_generator import generate_rating
from review_generator import generate_review_count
from stock_generator import generate_stock

INPUT_FILE = "src/scripts/catalog/clean_products.csv"

df = pd.read_csv(INPUT_FILE)

print(f"Products : {len(df)}")

df["category"] = None
df["sub_category"] = None
df["category_path"] = None

df["attributes"] = None
df["image_urls"] = None

df["rating"] = None
df["review_count"] = None
df["stock_quantity"] = None

for index, row in df.iterrows():

    category, sub_category, category_path = parse_category_tree(
        row["product_category_tree"]
    )

    df.at[index, "category"] = category

    df.at[index, "sub_category"] = sub_category

    df.at[index, "category_path"] = str(category_path)

    attributes = parse_specifications(
        row["product_specifications"]
    )

    df.at[index, "attributes"] = str(attributes)

    images = parse_images(
        row["image"]
    )

    df.at[index, "image_urls"] = str(images)

    rating = generate_rating(
        row["price"]
    )

    df.at[index, "rating"] = rating

    df.at[index, "review_count"] = generate_review_count(
        rating
    )

    df.at[index, "stock_quantity"] = generate_stock(
        row["price"]
    )

    OUTPUT_FILE = "src/scripts/catalog/enhanced_products.csv"

df.to_csv(
    OUTPUT_FILE,
    index=False
)

print("Saved successfully.")