import random


def generate_review_count(rating):

    """
    Better products generally have more reviews.
    """

    if rating >= 4.8:

        return random.randint(5000, 25000)

    elif rating >= 4.5:

        return random.randint(1500, 8000)

    elif rating >= 4.2:

        return random.randint(500, 3000)

    elif rating >= 4.0:

        return random.randint(100, 1000)

    else:

        return random.randint(10, 300)