from pathlib import Path
import sys

PROJECT_ROOT = Path(__file__).resolve().parents[3]
SRC_ROOT = PROJECT_ROOT / "src"

# Add BOTH directories
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

if str(SRC_ROOT) not in sys.path:
    sys.path.insert(0, str(SRC_ROOT))
import pandas as pd

from database.database import SessionLocal

from database.models import (
    Product,
    ProductView,
    Wishlist,
    CartEvent,
    RatingReview,
    Recommendation,
    RecommendationFeedback,
    OrderItem,
)

from category_parser import parse_category_tree
from specification_parser import parse_specifications
from image_parser import parse_images

from rating_generator import generate_rating
from review_generator import generate_review_count
from stock_generator import generate_stock
from date_generator import generate_created_at

csv_path = SRC_ROOT / "scripts" / "catalog" / "clean_products.csv"

df = pd.read_csv(csv_path)

print(f"Products to import : {len(df)}")

db = SessionLocal()
db.query(OrderItem).delete()

db.query(RecommendationFeedback).delete()

db.query(Recommendation).delete()

db.query(RatingReview).delete()

db.query(Wishlist).delete()

db.query(CartEvent).delete()

db.query(ProductView).delete()

db.query(Product).delete()

db.commit()


print("Old products deleted.")

for _, row in df.iterrows():

    category, sub_category, category_path = parse_category_tree(
        row["product_category_tree"]
    )

    attributes = parse_specifications(
        row["product_specifications"]
    )

    images = parse_images(
        row["image"]
    )

    price = float(
        row["discounted_price"]
        if pd.notna(row["discounted_price"])
        else row["retail_price"]
    )

    rating = generate_rating(price)

    review_count = generate_review_count(rating)

    stock = generate_stock(price)

    created_at = generate_created_at(category)

    product = Product(
        sku=row["pid"],
        name=row["product_name"],
        description="" if pd.isna(row["description"]) else row["description"],
        category=category,
        sub_category=sub_category,
        category_path=category_path,
        brand=row["brand"],
        price=price,
        rating=rating,
        review_count=review_count,
        image_urls=images,
        attributes=attributes,
        stock_quantity=stock,
        product_url=row["product_url"],
        is_active=True,
        created_at=created_at,
    )

    db.add(product)

db.commit()
db.close()

print("Products imported successfully.")