from pathlib import Path
import sys

from sqlalchemy import func, select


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
    Search,
    User,
    Wishlist,
)


TABLES = (
    ("users", User),
    ("products", Product),
    ("product_views", ProductView),
    ("searches", Search),
    ("wishlists", Wishlist),
    ("cart_events", CartEvent),
    ("orders", Order),
    ("order_items", OrderItem),
    ("ratings_reviews", RatingReview),
)


def count_rows() -> None:
    with SessionLocal() as db:
        for table_name, model in TABLES:
            count = db.scalar(select(func.count()).select_from(model))
            print(f"{table_name}: {count}")


if __name__ == "__main__":
    count_rows()
