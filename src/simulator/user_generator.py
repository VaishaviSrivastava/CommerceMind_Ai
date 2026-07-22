import random
import uuid

from sqlalchemy.orm import Session

from database.models import Product, User
from services.auth_service import AuthService
from simulator.config import NUM_USERS
from simulator.persona_generator import generate_persona


FIRST_NAMES = [
    "Aarav", "Vivaan", "Aditya", "Arjun", "Kabir", "Vihaan",
    "Rohan", "Rahul", "Karan", "Yash", "Ishaan", "Ayaan",
    "Ananya", "Diya", "Riya", "Aditi", "Meera", "Sneha",
    "Nisha", "Priya", "Aisha", "Kavya", "Pooja", "Neha"
]

LAST_NAMES = [
    "Sharma", "Verma", "Singh", "Gupta", "Patel", "Agarwal",
    "Mehta", "Reddy", "Nair", "Joshi", "Jain", "Kapoor"
]

CITIES = [
    "Delhi",
    "Mumbai",
    "Bengaluru",
    "Hyderabad",
    "Chennai",
    "Lucknow",
    "Pune",
    "Ahmedabad",
    "Kolkata",
    "Jaipur"
]

AGE_GROUPS = [
    "18-24",
    "25-34",
    "35-44",
    "45-54"
]

PRICE_SENSITIVITY = [
    "low",
    "medium",
    "high"
]

GENDERS = [
    "Male",
    "Female"
]


def generate_users(db: Session):

    print("=" * 60)
    print("GENERATING SYNTHETIC USERS")
    print("=" * 60)

    existing_users = db.query(User).count()

    users_to_create = max(0, NUM_USERS - existing_users)

    print(f"Existing Users : {existing_users}")
    print(f"Users To Create : {users_to_create}")

    if users_to_create == 0:
        print("Required number of users already exist.")
        return db.query(User).all()

    categories = [
        row[0]
        for row in db.query(Product.category).distinct().all()
    ]

    print(f"Loaded {len(categories)} categories.")

    auth_service = AuthService(db)

    users = []

    for i in range(users_to_create):

        persona = generate_persona(categories)

        first = random.choice(FIRST_NAMES)
        last = random.choice(LAST_NAMES)

        full_name = f"{first} {last}"

        email = (
            f"{first.lower()}."
            f"{last.lower()}."
            f"{existing_users + i + 1}@commercemind.ai"
        )

        password_hash = auth_service.hash_password(
            "Password@123"
        )

        user = User(

            email=email,

            full_name=full_name,

            password_hash=password_hash,

            age_group=random.choice(
                AGE_GROUPS
            ),

            gender_optional=random.choice(
                GENDERS
            ),

            phone=f"9{random.randint(100000000,999999999)}",

            city=random.choice(
                CITIES
            ),

            country="India",

            preferred_categories=persona.primary_categories,

            price_sensitivity=random.choice(
                PRICE_SENSITIVITY
            ),

            is_active=True,

            active_cart_id=f"cart-{uuid.uuid4().hex}"

        )

        users.append(user)

    db.add_all(users)

    db.commit()

    print(f"{len(users)} synthetic users created successfully.")

    return db.query(User).all()