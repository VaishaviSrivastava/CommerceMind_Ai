from decimal import Decimal
from pathlib import Path
import sys


PROJECT_ROOT = Path(__file__).resolve().parents[2]
SRC_ROOT = PROJECT_ROOT / "src"
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))
if str(SRC_ROOT) not in sys.path:
    sys.path.insert(0, str(SRC_ROOT))

from database.database import SessionLocal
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


def seed_data() -> None:
    db = SessionLocal()
    try:
        if db.query(User).first():
            print("Seed data already exists. Skipping.")
            return

        users = [
            User(
                email="ava@example.com",
                full_name="Ava Sharma",
                password_hash="seed-password-hash",
                age_group="25-34",
                gender_optional="female",
                city="New York",
                country="USA",
                preferred_categories=["Footwear", "Accessories"],
                price_sensitivity="medium",
            ),
            User(
                email="liam@example.com",
                full_name="Liam Carter",
                password_hash="seed-password-hash",
                age_group="25-34",
                gender_optional="male",
                city="Austin",
                country="USA",
                preferred_categories=["Wearables", "Footwear"],
                price_sensitivity="low",
            ),
            User(
                email="mia@example.com",
                full_name="Mia Patel",
                password_hash="seed-password-hash",
                age_group="18-24",
                gender_optional="female",
                city="Chicago",
                country="USA",
                preferred_categories=["Bags", "Accessories"],
                price_sensitivity="high",
            ),
        ]

        products = [
            Product(
                sku="CM-SHOE-001",
                name="AeroRun Sneakers",
                description="Lightweight everyday running sneakers.",
                category="Footwear",
                sub_category="Running Shoes",
                brand="StrideLab",
                price=Decimal("89.99"),
                rating=Decimal("4.60"),
                image_url="https://example.com/images/aerorun-sneakers.jpg",
                stock_quantity=120,
                attributes={"color": "black", "size_range": "6-12"},
            ),
            Product(
                sku="CM-BAG-001",
                name="Urban Daypack",
                description="Compact backpack with laptop storage.",
                category="Bags",
                sub_category="Backpacks",
                brand="CarryCo",
                price=Decimal("64.50"),
                rating=Decimal("4.40"),
                image_url="https://example.com/images/urban-daypack.jpg",
                stock_quantity=80,
                attributes={"capacity_liters": 22, "water_resistant": True},
            ),
            Product(
                sku="CM-WATCH-001",
                name="PulseFit Watch",
                description="Fitness watch with heart-rate tracking.",
                category="Wearables",
                sub_category="Fitness Watches",
                brand="PulseFit",
                price=Decimal("129.00"),
                rating=Decimal("4.30"),
                image_url="https://example.com/images/pulsefit-watch.jpg",
                stock_quantity=45,
                attributes={"battery_days": 7, "bluetooth": True},
            ),
            Product(
                sku="CM-BOTTLE-001",
                name="Steel Hydration Bottle",
                description="Insulated stainless-steel water bottle.",
                category="Accessories",
                sub_category="Bottles",
                brand="HydraWorks",
                price=Decimal("24.99"),
                rating=Decimal("4.80"),
                image_url="https://example.com/images/steel-hydration-bottle.jpg",
                stock_quantity=200,
                attributes={"capacity_ml": 750, "insulated": True},
            ),
        ]

        db.add_all(users + products)
        db.flush()

        order = Order(
            user_id=users[0].id,
            order_number="CM-100001",
            status="paid",
            payment_status="paid",
            total_amount=Decimal("154.49"),
            currency="USD",
        )
        db.add(order)
        db.flush()

        db.add_all(
            [
                OrderItem(
                    order_id=order.id,
                    product_id=products[0].id,
                    quantity=1,
                    unit_price=products[0].price,
                    line_total=products[0].price,
                ),
                OrderItem(
                    order_id=order.id,
                    product_id=products[1].id,
                    quantity=1,
                    unit_price=products[1].price,
                    line_total=products[1].price,
                ),
                ProductView(user_id=users[0].id, product_id=products[2].id, session_id="seed-session-1", source="home"),
                ProductView(user_id=users[1].id, product_id=products[0].id, session_id="seed-session-2", source="search"),
                Search(user_id=users[1].id, query="running shoes", category="Footwear", results_count=12),
                CartEvent(
                    user_id=users[2].id,
                    product_id=products[3].id,
                    event_type="added_to_cart",
                    quantity=2,
                    cart_id="seed-cart-1",
                ),
                Wishlist(user_id=users[1].id, product_id=products[2].id),
                RatingReview(
                    user_id=users[0].id,
                    product_id=products[0].id,
                    rating=5,
                    review_title="Comfortable daily shoes",
                    review_text="Good support and lightweight feel.",
                    is_verified_purchase=True,
                ),
            ]
        )

        recommendation = Recommendation(
            user_id=users[0].id,
            product_id=products[3].id,
            recommendation_type="cross_sell_recommendations",
            algorithm="association_rules",
            score=Decimal("0.820000"),
            explanation="Customers who bought AeroRun Sneakers often add a hydration bottle.",
            context={"source_product_id": products[0].id},
        )
        db.add(recommendation)
        db.flush()

        db.add(
            RecommendationFeedback(
                recommendation_id=recommendation.id,
                user_id=users[0].id,
                product_id=products[3].id,
                feedback_type="clicked",
                session_id="seed-session-1",
                feedback_metadata={"placement": "product_detail"},
            )
        )

        db.commit()
        print("CommerceMind AI seed data inserted.")
    except Exception:
        db.rollback()
        raise
    finally:
        db.close()


if __name__ == "__main__":
    seed_data()
