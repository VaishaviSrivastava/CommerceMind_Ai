from __future__ import annotations

import argparse
import random
import sys
from collections import defaultdict
from datetime import datetime, timedelta
from decimal import Decimal
from pathlib import Path
from uuid import uuid4

from faker import Faker
from sqlalchemy import delete, select


PROJECT_ROOT = Path(__file__).resolve().parents[2]
SRC_ROOT = PROJECT_ROOT / "src"
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))
if str(SRC_ROOT) not in sys.path:
    sys.path.insert(0, str(SRC_ROOT))

from database.database import Base, SessionLocal, engine
from database.models import (
    CartEvent,
    Order,
    OrderItem,
    Product,
    ProductView,
    RatingReview,
    Recommendation,
    RecommendationFeedback,
    Search,
    User,
    Wishlist,
)


USER_COUNT = 1_000
PRODUCT_COUNT = 500
PRODUCT_VIEW_COUNT = 10_000
SEARCH_COUNT = 5_000
WISHLIST_COUNT = 3_000
CART_EVENT_COUNT = 3_000
ORDER_COUNT = 5_000
ORDER_ITEM_COUNT = 15_000
RATING_COUNT = 2_000

CATEGORIES = {
    "Electronics": ["Mobiles", "Laptops", "Headphones", "Smart Watches", "Cameras"],
    "Fashion": ["Shirts", "Jeans", "Shoes", "Dresses", "Jackets"],
    "Home": ["Furniture", "Kitchen", "Decor", "Storage", "Bedding"],
    "Beauty": ["Skincare", "Haircare", "Makeup", "Fragrance", "Wellness"],
    "Sports": ["Fitness", "Outdoor", "Cycling", "Running", "Yoga"],
    "Grocery": ["Snacks", "Beverages", "Breakfast", "Pantry", "Organic"],
    "Books": ["Fiction", "Business", "Technology", "Self Help", "Children"],
    "Toys": ["Learning", "Action Figures", "Board Games", "Puzzles", "STEM"],
}
PRICE_SENSITIVITY = ["low", "medium", "high"]
AGE_GROUPS = ["18-24", "25-34", "35-44", "45-54", "55+"]
GENDERS = ["female", "male", "non_binary", "prefer_not_to_say"]
ORDER_PAYMENT_STATES = [
    ("placed", "paid"),
    ("packed", "paid"),
    ("shipped", "paid"),
    ("out_for_delivery", "paid"),
    ("delivered", "paid"),
    ("delivered", "paid"),
    ("delivered", "paid"),
    ("pending", "pending"),
    ("cancelled", "failed"),
    ("refunded", "refunded"),
]
CART_EVENTS = ["added_to_cart", "removed_from_cart", "quantity_updated", "abandoned"]
VIEW_SOURCES = ["home", "search", "category", "product_detail", "recommendation", "campaign"]

fake = Faker()


def random_datetime(days_back: int = 180) -> datetime:
    return fake.date_time_between(
        start_date=datetime.now() - timedelta(days=days_back),
        end_date=datetime.now(),
    )


def money(min_value: float, max_value: float) -> Decimal:
    return Decimal(str(round(random.uniform(min_value, max_value), 2)))


def create_schema() -> None:
    Base.metadata.create_all(bind=engine)


def reset_tables() -> None:
    with SessionLocal() as db:
        for model in (
            RecommendationFeedback,
            Recommendation,
            RatingReview,
            Wishlist,
            CartEvent,
            Search,
            ProductView,
            OrderItem,
            Order,
            Product,
            User,
        ):
            db.execute(delete(model))
        db.commit()


def insert_users(run_id: str) -> list[int]:
    rows = []
    for index in range(USER_COUNT):
        selected_categories = random.sample(list(CATEGORIES.keys()), random.randint(1, 4))
        created_at = random_datetime(365)
        rows.append(
            {
                "email": f"user_{run_id}_{index}@example.com",
                "full_name": fake.name(),
                "password_hash": fake.sha256(),
                "age_group": random.choice(AGE_GROUPS),
                "gender_optional": random.choice(GENDERS),
                "phone": fake.msisdn()[:32],
                "city": fake.city(),
                "country": fake.country(),
                "preferred_categories": selected_categories,
                "price_sensitivity": random.choice(PRICE_SENSITIVITY),
                "is_active": random.random() > 0.03,
                "created_at": created_at,
                "updated_at": created_at,
            }
        )

    with SessionLocal() as db:
        db.bulk_insert_mappings(User, rows)
        db.commit()
        return list(db.scalars(select(User.id).where(User.email.like(f"user_{run_id}_%@example.com"))))


def insert_products(run_id: str) -> list[Product]:
    brands = [fake.company().replace(",", "")[:120] for _ in range(60)]
    rows = []

    for index in range(PRODUCT_COUNT):
        category = random.choice(list(CATEGORIES.keys()))
        sub_category = random.choice(CATEGORIES[category])
        product_name = f"{fake.word().title()} {sub_category} {fake.word().title()}"
        created_at = random_datetime(365)
        rows.append(
            {
                "sku": f"CM-{run_id}-{index:04d}",
                "name": product_name,
                "description": fake.paragraph(nb_sentences=3),
                "category": category,
                "sub_category": sub_category,
                "brand": random.choice(brands),
                "price": money(5, 2_000),
                "rating": Decimal(str(round(random.uniform(3.0, 5.0), 2))),
                "image_url": f"https://example.com/products/{run_id}/{index:04d}.jpg",
                "stock_quantity": random.randint(0, 1_000),
                "attributes": {
                    "color": fake.color_name(),
                    "material": random.choice(["cotton", "steel", "plastic", "leather", "wood", "glass"]),
                    "is_returnable": random.random() > 0.1,
                },
                "is_active": random.random() > 0.02,
                "created_at": created_at,
                "updated_at": created_at,
            }
        )

    with SessionLocal() as db:
        db.bulk_insert_mappings(Product, rows)
        db.commit()
        return list(db.scalars(select(Product).where(Product.sku.like(f"CM-{run_id}-%"))))


def insert_product_views(user_ids: list[int], products: list[Product]) -> None:
    rows = []
    product_ids = [product.id for product in products]
    for _ in range(PRODUCT_VIEW_COUNT):
        event_time = random_datetime(120)
        rows.append(
            {
                "user_id": random.choice(user_ids),
                "product_id": random.choice(product_ids),
                "view_time": event_time,
                "session_id": str(uuid4()),
                "source": random.choice(VIEW_SOURCES),
                "created_at": event_time,
                "updated_at": event_time,
            }
        )

    with SessionLocal() as db:
        db.bulk_insert_mappings(ProductView, rows)
        db.commit()


def insert_searches(user_ids: list[int]) -> None:
    rows = []
    category_names = list(CATEGORIES.keys())
    search_terms = [
        "wireless headphones",
        "running shoes",
        "office chair",
        "face serum",
        "protein snacks",
        "laptop backpack",
        "smart watch",
        "cotton shirt",
        "coffee mug",
        "business books",
    ]

    for _ in range(SEARCH_COUNT):
        search_time = random_datetime(120)
        category = random.choice(category_names)
        rows.append(
            {
                "user_id": random.choice(user_ids),
                "query": random.choice(search_terms),
                "search_time": search_time,
                "category": category,
                "results_count": random.randint(0, 80),
                "session_id": str(uuid4()),
                "created_at": search_time,
                "updated_at": search_time,
            }
        )

    with SessionLocal() as db:
        db.bulk_insert_mappings(Search, rows)
        db.commit()


def unique_user_product_pairs(user_ids: list[int], product_ids: list[int], count: int) -> list[tuple[int, int]]:
    pairs: set[tuple[int, int]] = set()
    while len(pairs) < count:
        pairs.add((random.choice(user_ids), random.choice(product_ids)))
    return list(pairs)


def insert_wishlists(user_ids: list[int], product_ids: list[int]) -> None:
    rows = []
    for user_id, product_id in unique_user_product_pairs(user_ids, product_ids, WISHLIST_COUNT):
        created_at = random_datetime(180)
        rows.append(
            {
                "user_id": user_id,
                "product_id": product_id,
                "created_at": created_at,
                "updated_at": created_at,
            }
        )

    with SessionLocal() as db:
        db.bulk_insert_mappings(Wishlist, rows)
        db.commit()


def insert_cart_events(user_ids: list[int], product_ids: list[int]) -> None:
    rows = []
    for _ in range(CART_EVENT_COUNT):
        event_time = random_datetime(90)
        rows.append(
            {
                "user_id": random.choice(user_ids),
                "product_id": random.choice(product_ids),
                "event_type": random.choice(CART_EVENTS),
                "event_time": event_time,
                "quantity": random.randint(1, 5),
                "cart_id": f"cart-{fake.uuid4()}",
                "session_id": str(uuid4()),
                "created_at": event_time,
                "updated_at": event_time,
            }
        )

    with SessionLocal() as db:
        db.bulk_insert_mappings(CartEvent, rows)
        db.commit()


def insert_orders_and_items(user_ids: list[int], products: list[Product], run_id: str) -> None:
    product_lookup = {product.id: product for product in products}
    product_ids = list(product_lookup)
    order_rows = []
    item_rows_by_order_number = defaultdict(list)

    for index in range(ORDER_COUNT):
        order_date = random_datetime(180)
        order_number = f"ORD-{run_id}-{index:06d}"
        selected_product_ids = random.sample(product_ids, 3)
        total_amount = Decimal("0.00")
        order_status, payment_status = random.choice(ORDER_PAYMENT_STATES)

        for product_id in selected_product_ids:
            product = product_lookup[product_id]
            quantity = random.randint(1, 4)
            discount_multiplier = Decimal(str(round(random.uniform(0.85, 1.0), 2)))
            selling_price = (product.price * discount_multiplier).quantize(Decimal("0.01"))
            line_total = (selling_price * quantity).quantize(Decimal("0.01"))
            total_amount += line_total
            item_rows_by_order_number[order_number].append(
                {
                    "product_id": product_id,
                    "quantity": quantity,
                    "unit_price": selling_price,
                    "line_total": line_total,
                    "created_at": order_date,
                    "updated_at": order_date,
                }
            )

        order_rows.append(
            Order(
                user_id=random.choice(user_ids),
                order_number=order_number,
                order_date=order_date,
                status=order_status,
                payment_status=payment_status,
                total_amount=total_amount.quantize(Decimal("0.01")),
                currency="USD",
                created_at=order_date,
                updated_at=order_date,
            )
        )

    with SessionLocal() as db:
        db.add_all(order_rows)
        db.flush()

        item_rows = []
        for order in order_rows:
            for item in item_rows_by_order_number[order.order_number]:
                item["order_id"] = order.id
                item_rows.append(item)

        db.bulk_insert_mappings(OrderItem, item_rows)
        db.commit()


def insert_ratings(user_ids: list[int], product_ids: list[int]) -> None:
    rows = []
    review_templates = [
        "Great quality and fast delivery.",
        "Good value for the price.",
        "The product matched the description.",
        "Useful product, would consider buying again.",
        "Packaging was good and the item works as expected.",
        "Decent option, but there is room for improvement.",
    ]

    for user_id, product_id in unique_user_product_pairs(user_ids, product_ids, RATING_COUNT):
        review_date = random_datetime(180)
        rows.append(
            {
                "user_id": user_id,
                "product_id": product_id,
                "rating": random.choices([1, 2, 3, 4, 5], weights=[2, 5, 15, 38, 40], k=1)[0],
                "review_title": fake.sentence(nb_words=5)[:255],
                "review_text": random.choice(review_templates),
                "review_date": review_date,
                "is_verified_purchase": random.random() > 0.2,
                "created_at": review_date,
                "updated_at": review_date,
            }
        )

    with SessionLocal() as db:
        db.bulk_insert_mappings(RatingReview, rows)
        db.commit()


def generate_synthetic_data(reset: bool = False) -> None:
    create_schema()
    if reset:
        reset_tables()

    run_id = datetime.now().strftime("%Y%m%d%H%M%S")
    random.seed(run_id)
    Faker.seed(int(run_id[-8:]))

    user_ids = insert_users(run_id)
    products = insert_products(run_id)
    product_ids = [product.id for product in products]

    insert_product_views(user_ids, products)
    insert_searches(user_ids)
    insert_wishlists(user_ids, product_ids)
    insert_cart_events(user_ids, product_ids)
    insert_orders_and_items(user_ids, products, run_id)
    insert_ratings(user_ids, product_ids)

    print("Synthetic data inserted into MySQL.")
    print(f"Users: {USER_COUNT}")
    print(f"Products: {PRODUCT_COUNT}")
    print(f"Product views: {PRODUCT_VIEW_COUNT}")
    print(f"Searches: {SEARCH_COUNT}")
    print(f"Wishlist events: {WISHLIST_COUNT}")
    print(f"Cart events: {CART_EVENT_COUNT}")
    print(f"Orders: {ORDER_COUNT}")
    print(f"Order items: {ORDER_ITEM_COUNT}")
    print(f"Ratings/reviews: {RATING_COUNT}")


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Generate realistic CommerceMind AI synthetic data.")
    parser.add_argument(
        "--reset",
        action="store_true",
        help="Delete existing CommerceMind AI rows before generating new synthetic data.",
    )
    return parser.parse_args()


if __name__ == "__main__":
    args = parse_args()
    generate_synthetic_data(reset=args.reset)
