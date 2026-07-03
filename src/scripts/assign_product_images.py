import os
import random
from pathlib import Path

from sqlalchemy.orm import Session

from database.database import SessionLocal
from database.models import Product
from utils.category_mappings import SUBCATEGORY_MAPPING


ASSETS_DIR = Path("assets/products")


def get_random_image(category, subcategory):

    mapped_subcategory = SUBCATEGORY_MAPPING.get(
    subcategory,
    subcategory
)

    folder = ASSETS_DIR / category / mapped_subcategory
    if not folder.exists():
        return None

    images = list(folder.glob("*.jpg"))

    if len(images) == 0:
        return None

    return str(random.choice(images))


def assign_images():

    db: Session = SessionLocal()

    products = db.query(Product).all()

    updated = 0

    for product in products:

        image = get_random_image(
            product.category,
            product.sub_category
        )

        if image:

            product.image_urls = [image]
            updated += 1

    db.commit()
    db.close()

    print(f"Updated {updated} products.")

    db.commit()

    db.close()

    print(f"{updated} products updated.")


if __name__ == "__main__":
    assign_images()