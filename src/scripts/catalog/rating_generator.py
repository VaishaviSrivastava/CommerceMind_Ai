import random


def generate_rating(price):

    """
    Generate realistic rating based on price.
    """

    if price < 300:

        return round(random.uniform(3.7, 4.4), 1)

    elif price < 1000:

        return round(random.uniform(3.9, 4.6), 1)

    elif price < 5000:

        return round(random.uniform(4.1, 4.8), 1)

    elif price < 20000:

        return round(random.uniform(4.2, 4.9), 1)

    else:

        return round(random.uniform(4.3, 5.0), 1)