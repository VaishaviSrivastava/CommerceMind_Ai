from dataclasses import dataclass
import random


@dataclass
class Persona:

    name: str

    budget: str

    primary_categories: list[str]

    secondary_categories: list[str]


PERSONA_NAMES = [

    "Fashion Shopper",

    "Electronics Enthusiast",

    "Sports Lover",

    "Beauty Shopper",

    "Home Shopper",

    "Book Lover",

    "Budget Buyer",

    "Premium Buyer",

    "Mixed Shopper",

    "Occasional Shopper",

]


BUDGETS = [

    "low",

    "medium",

    "high",

]


def generate_persona(categories):

    shuffled = categories.copy()

    random.shuffle(shuffled)

    return Persona(

        name=random.choice(PERSONA_NAMES),

        budget=random.choice(BUDGETS),

        primary_categories=shuffled[:3],

        secondary_categories=shuffled[3:5],

    )