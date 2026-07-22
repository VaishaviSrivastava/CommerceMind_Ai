from database.database import SessionLocal

from simulator.user_generator import generate_users
from simulator.shopping_session import ShoppingSessionSimulator


def main():

    with SessionLocal() as db:

        print("=" * 80)
        print("COMMERCEMIND AI DATA SIMULATOR")
        print("=" * 80)

        generate_users(db)

        simulator = ShoppingSessionSimulator(db)

        simulator.run()

        print("=" * 80)
        print("SIMULATION COMPLETED SUCCESSFULLY")
        print("=" * 80)


if __name__ == "__main__":
    main()