from datetime import datetime, timedelta
import random


CATEGORY_DAYS = {

    # Fast-moving categories
    "Electronics": (0, 180),
    "Mobiles & Accessories": (0, 180),
    "Computers": (0, 180),

    # Fashion changes frequently
    "Clothing": (0, 120),
    "Footwear": (0, 120),
    "Watches": (0, 150),
    "Jewellery": (0, 200),

    # Home products remain longer
    "Furniture": (30, 365),
    "Home Decor": (30, 365),
    "Kitchen & Dining": (30, 365),

    # Books stay available for years
    "Books": (30, 730),

    # Health & Beauty
    "Beauty and Personal Care": (0, 180),

    # Sports
    "Sports & Fitness": (0, 240),

    # Pets
    "Pet Supplies": (0, 180),
}


def generate_created_at(category):

    today = datetime.now()

    minimum, maximum = CATEGORY_DAYS.get(
        category,
        (30, 365)
    )

    days = random.randint(minimum, maximum)

    return today - timedelta(days=days)