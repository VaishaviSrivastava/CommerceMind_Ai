import random


def generate_stock(price):

    """
    Expensive products usually have lower stock.
    """

    if price < 300:

        return random.randint(150, 500)

    elif price < 1000:

        return random.randint(80, 250)

    elif price < 5000:

        return random.randint(30, 120)

    elif price < 20000:

        return random.randint(10, 40)

    else:

        return random.randint(2, 15)