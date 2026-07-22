from __future__ import annotations
from sqlalchemy import func
import random
import uuid
from decimal import Decimal
from simulator.config import MIN_SESSIONS, MAX_SESSIONS
from sqlalchemy import exists
from collections import defaultdict
from simulator.config import CART_TO_ORDER
from simulator.config import VIEW_TO_CART
from simulator.config import (
    DEBUG_SIMULATOR,
    VIEW_TO_CART,
    VIEW_TO_WISHLIST,
    CART_TO_ORDER,
    RATING_PROBABILITY,
    MIN_SESSIONS,
    MAX_SESSIONS,
)

from sqlalchemy.orm import Session

from database.models import (
    User,
    Product,
    Search,
    ProductView,
    Wishlist,
    CartEvent,
    Order,
    OrderItem,
    RatingReview,
)
REVIEWS = {
    5: [
        ("Excellent Product", "Absolutely loved it. Highly recommended."),
        ("Worth Every Penny", "Quality exceeded my expectations."),
        ("Amazing Purchase", "One of the best products I have bought."),
        ("Highly Recommended", "Very satisfied with the quality."),
        ("Fantastic", "Exceeded my expectations."),
    ],

    4: [
        ("Good Product", "Overall a very good purchase."),
        ("Satisfied", "Quality is good for the price."),
        ("Nice Purchase", "Happy with the product."),
        ("Value for Money", "Would recommend to others."),
        ("Works Well", "No major complaints."),
    ],

    3: [
        ("Average", "The product is okay but could be better."),
        ("Decent", "Does the job but nothing special."),
        ("Acceptable", "Quality is average."),
        ("Fair Product", "Expected a little better."),
        ("Not Bad", "Overall an average experience."),
    ],

    2: [
        ("Needs Improvement", "Quality did not meet expectations."),
        ("Disappointed", "There are better alternatives."),
        ("Poor Packaging", "The product is okay but packaging was bad."),
    ],

    1: [
        ("Very Poor", "Completely disappointed with the purchase."),
        ("Not Recommended", "Would not buy again."),
        ("Bad Quality", "Product quality was poor."),
    ],
}

class ShoppingSessionSimulator:

    def __init__(self, db: Session):

        self.db = db

        print("Loading users...")

        self.users = (
            db.query(User)
            .filter(User.is_active == True)
            .all()
        )

        print("Loading products...")

        self.products = (
            db.query(Product)
            .filter(Product.is_active == True)
            .all()
        )

        print(f"Users Loaded : {len(self.users)}")
        print(f"Products Loaded : {len(self.products)}")

        # -------------------------------------------------
        # Product Indexes
        # -------------------------------------------------

        self.products_by_category = defaultdict(list)
        self.products_by_subcategory = defaultdict(list)
        self.products_by_brand = defaultdict(list)
        self.products_by_price = defaultdict(list)

        # category -> available subcategories
        self.subcategories_by_category = defaultdict(set)

        # category -> brand -> products
        self.products_by_category_brand = defaultdict(
            lambda: defaultdict(list)
        )

        # price bucket -> products
        self.products_by_price_bucket = defaultdict(list)

        print("Building Product Indexes...")

        for product in self.products:

            # Category
            self.products_by_category[
                product.category
            ].append(product)

            # Subcategory
            self.products_by_subcategory[
                product.sub_category
            ].append(product)

            # Brand
            self.products_by_brand[
                product.brand
            ].append(product)

            # Category -> Subcategory

            if (
                product.category
                and product.sub_category
            ):

                self.subcategories_by_category[
                    product.category
                ].add(product.sub_category)

            # Category -> Brand

            self.products_by_category_brand[
                product.category
            ][
                product.brand
            ].append(product)

            # Price Bucket

            if product.price is not None:

                bucket = int(
                    float(product.price) // 500
                )

                self.products_by_price[
                    bucket
                ].append(product)

                self.products_by_price_bucket[
                    bucket
                ].append(product)

        # Convert sets into lists

        self.subcategories_by_category = {

            category: list(subcategories)

            for category, subcategories in
            self.subcategories_by_category.items()

        }

        print("Indexes Built")
        # -------------------------------------------------
        # Active Catalog
        # -------------------------------------------------

        ACTIVE_CATEGORIES = [

            "Home & Kitchen",

            "Beauty and Personal Care",

            "Clothing",

            "Footwear",

            "Bags, Wallets & Belts",

            "Jewellery",

        ]

        self.popular_products = defaultdict(list)
        self.medium_products = defaultdict(list)
        self.rare_products = defaultdict(list)

        print("Building Active Catalog...")

        for category in ACTIVE_CATEGORIES:

            products = self.products_by_category.get(category, []).copy()

            if not products:
                continue

            random.shuffle(products)

            total = len(products)

            popular_end = max(30, int(total * 0.20))

            medium_end = popular_end + max(50, int(total * 0.30))

            self.popular_products[category] = products[:popular_end]

            self.medium_products[category] = products[
                popular_end:medium_end
            ]

            self.rare_products[category] = products[
                medium_end:
            ]

        print("=" * 60)

        for category in ACTIVE_CATEGORIES:

            print(

                category,

                " Popular:",

                len(self.popular_products[category]),

                " Medium:",

                len(self.medium_products[category]),

                " Rare:",

                len(self.rare_products[category]),

            )

        print("=" * 60)

        print(
            f"Categories : "
            f"{len(self.products_by_category)}"
        )

        print(
            f"Subcategories : "
            f"{len(self.products_by_subcategory)}"
        )

        print(
            f"Brands : "
            f"{len(self.products_by_brand)}"
        )

        print(
            f"Price Buckets : "
            f"{len(self.products_by_price)}"
        )

        # -------------------------------------------------
        # Cache
        # -------------------------------------------------

        self.user_wishlists = {}

        self.user_purchase_history = defaultdict(list)

        self.user_view_history = defaultdict(list)

        self.user_brand_history = defaultdict(list)
    
    def run(self):

        print("=" * 80)
        print("STARTING SHOPPING SESSION SIMULATION")
        print("=" * 80)

        total_sessions = 0
        total_orders = 0
        total_views = 0

        for index, user in enumerate(self.users, start=1):

            sessions = random.randint(
                MIN_SESSIONS,
                MAX_SESSIONS,
            )

            for _ in range(sessions):

                stats = self.simulate_session(user)

                if stats:

                    total_orders += stats["orders"]
                    total_views += stats["views"]

                total_sessions += 1

            if index % 25 == 0:

                print(
                    f"Processed {index}/{len(self.users)} users..."
                )

        self.db.commit()

        self.update_product_statistics()

        print("=" * 80)
        print("SIMULATION SUMMARY")
        print("=" * 80)

        print(f"Users               : {len(self.users)}")
        print(f"Sessions            : {total_sessions}")
        print(f"Orders              : {total_orders}")
        print(f"Views               : {total_views}")

        print("=" * 80)

    def simulate_session(self, user):

        session_id = uuid.uuid4().hex

        # ---------------------------------
        # Choose products for this session
        # ---------------------------------

        products = self.choose_products(user)

        if not products:
            return {
                "views": 0,
                "orders": 0,
            }

        # ---------------------------------
        # Search
        # ---------------------------------

        self.simulate_search(
            user,
            session_id,
            products,
        )

        # ---------------------------------
        # Views
        # ---------------------------------

        viewed_products = self.simulate_views(
            user,
            session_id,
            products,
        )

        # ---------------------------------
        # Wishlist
        # ---------------------------------

        self.simulate_wishlist(
            user,
            viewed_products,
        )

        # ---------------------------------
        # Cart
        # ---------------------------------

        cart_products = self.simulate_cart(
            user,
            session_id,
            viewed_products,
        )

        # ---------------------------------
        # Debug
        # ---------------------------------

        if DEBUG_SIMULATOR:

            print("=" * 60)

            print(f"User ID        : {user.id}")
            print(f"Products Chosen: {len(products)}")
            print(f"Viewed         : {len(viewed_products)}")
            print(f"Cart Items     : {len(cart_products)}")

        # ---------------------------------
        # Order
        # ---------------------------------

        purchased = []

        if cart_products:

            purchased = self.simulate_order(
                user,
                session_id,
                cart_products,
            )

            # ---------------------------------
            # Ratings
            # ---------------------------------

            if purchased:

                self.simulate_rating(
                    user,
                    purchased,
                )

        # ---------------------------------
        # Debug Summary
        # ---------------------------------

        if DEBUG_SIMULATOR:

            print(f"Purchased      : {len(purchased)}")
            print("=" * 60)

        # ---------------------------------
        # Return Session Statistics
        # ---------------------------------

        return {

            "views": len(viewed_products),

            "orders": 1 if purchased else 0,

            "cart_items": len(cart_products),

            "purchased_items": len(purchased),

        }

    def add_random_product(
            self,
            basket,
            candidates,
        ):

            available = [

                product

                for product in candidates

                if product.id not in basket

            ]

            if not available:
                return False

            product = random.choice(available)

            basket[product.id] = product

            return True
    
    def get_related_products(self, anchor):

        related = []

        subcategories = self.subcategories_by_category.get(
            anchor.category,
            [],
        )

        for subcategory in subcategories:

            # Skip the anchor's own subcategory
            if subcategory == anchor.sub_category:
                continue

            related.extend(
                self.products_by_subcategory.get(
                    subcategory,
                    [],
                )
            )

        return related
    
    def build_bundle(self, anchor):

        bundle = {}

        bundle[anchor.id] = anchor

        # ----------------------------
        # Same Brand
        # ----------------------------

        brand_products = [

            product

            for product in self.products_by_brand.get(
                anchor.brand,
                [],
            )

            if product.id != anchor.id

        ]

        random.shuffle(brand_products)

        for product in brand_products[:3]:

            bundle[product.id] = product

        # ----------------------------
        # Same Subcategory
        # ----------------------------

        subcategory_products = [

            product

            for product in self.products_by_subcategory.get(
                anchor.sub_category,
                [],
            )

            if product.id not in bundle

        ]

        random.shuffle(subcategory_products)

        for product in subcategory_products[:3]:

            bundle[product.id] = product

        # ----------------------------
        # Related Products
        # ----------------------------

        related = [

            product

            for product in self.get_related_products(anchor)

            if product.id not in bundle

        ]

        random.shuffle(related)

        for product in related[:2]:

            bundle[product.id] = product

        return list(bundle.values())
    
    def choose_products(self, user):

        preferred_categories = [

            category

            for category in (user.preferred_categories or [])

            if category in self.popular_products

        ]

        if not preferred_categories:

            preferred_categories = list(

                self.popular_products.keys()

            )

        category = random.choice(

            preferred_categories

        )

        tier = random.choices(

            [

                "popular",

                "medium",

                "rare",

            ],

            weights=[80, 15, 5],

            k=1,

        )[0]

        if tier == "popular":

            candidate_products = self.popular_products[category]

        elif tier == "medium":

            candidate_products = self.medium_products[category]

        else:

            candidate_products = self.rare_products[category]

        if not candidate_products:

            candidate_products = self.products_by_category.get(

                category,

                self.products,

            )

        anchor = random.choice(candidate_products)

        # 40% users purchase a reusable bundle

        if random.random() < 0.80:

            products = self.build_bundle(anchor)

            random.shuffle(products)

            return products

        basket = {
            anchor.id: anchor
        }

        target_size = random.randint(3, 6)

        while len(basket) < target_size:

            probability = random.random()

            # 45% Same Subcategory

            if probability < 0.45:

                pool = self.products_by_subcategory.get(
                    anchor.sub_category,
                    [],
                )

            # 30% Related Subcategory

            elif probability < 0.75:

                pool = self.get_related_products(anchor)

            # 20% Same Brand

            elif probability < 0.95:

                pool = self.products_by_brand.get(
                    anchor.brand,
                    [],
                )

            # 5% Similar Price

            else:

                if anchor.price is None:

                    pool = self.products

                else:

                    bucket = int(float(anchor.price) // 500)

                    pool = self.products_by_price_bucket.get(
                        bucket,
                        [],
                    )

            candidates = [

                product

                for product in pool

                if product.id not in basket

            ]

            if not candidates:
                continue

            selected = random.choice(candidates)

            basket[selected.id] = selected

        products = list(basket.values())

        random.shuffle(products)

        return products
            
    def build_search_query(self, product):

        options = [
            product.name,
            product.brand,
            product.category,
            product.sub_category,
            f"{product.brand} {product.category}",
            f"{product.brand} {product.sub_category}",
        ]

        return random.choice(options)
    
    def simulate_search(
        self,
        user,
        session_id,
        products,
    ):

        search_count = random.randint(
            1,
            min(
                3,
                len(products),
            ),
        )

        searched = random.sample(
            products,
            search_count,
        )

        for product in searched:

            search = Search(

                user_id=user.id,

                query=self.build_search_query(
                    product
                ),

                category=product.category,

                results_count=random.randint(
                    15,
                    150,
                ),

                session_id=session_id,

            )

            self.db.add(search)

    def get_view_source(self):

        return random.choices(

            population=[

                "search",

                "homepage",

                "recommendation",

                "category",

            ],

            weights=[

                45,

                20,

                20,

                15,

            ],

            k=1,

        )[0]
    

    def simulate_views(
        self,
        user,
        session_id,
        products,
    ):

        viewed = []

        for product in products:

            # Anchor product almost always viewed

            if len(viewed) == 0:

                viewed.append(product)

                continue

            # Remaining products

            if random.random() < 0.75:

                viewed.append(product)

        for product in viewed:

            view = ProductView(

                user_id=user.id,

                product_id=product.id,

                session_id=session_id,

                source=self.get_view_source(),

            )

            self.db.add(view)

        return viewed
    
    def simulate_wishlist(
        self,
        user,
        viewed_products,
    ):

        wishlisted = []

        if user.id not in self.user_wishlists:

            existing = (
                self.db.query(Wishlist.product_id)
                .filter(Wishlist.user_id == user.id)
                .all()
            )

            self.user_wishlists[user.id] = {
                row[0] for row in existing
            }

        for index, product in enumerate(viewed_products):

            probability = 0.60 if index == 0 else 0.35

            if random.random() > probability:
                continue

            if product.id in self.user_wishlists[user.id]:
                continue

            wishlist = Wishlist(
                user_id=user.id,
                product_id=product.id,
            )

            self.db.add(wishlist)

            self.user_wishlists[user.id].add(product.id)

            wishlisted.append(product)

        return wishlisted
    
    def simulate_cart(
        self,
        user,
        session_id,
        viewed_products,
    ):

        cart_products = []

        cart_id = user.active_cart_id

        for index, product in enumerate(viewed_products):

            probability = 0.75 if index == 0 else VIEW_TO_CART

            if random.random() > probability:
                continue

            quantity = random.randint(1, 2)

            add_event = CartEvent(

                user_id=user.id,

                product_id=product.id,

                event_type="added",

                quantity=quantity,

                cart_id=cart_id,

                session_id=session_id,

            )

            self.db.add(add_event)

            cart_products.append({

                "product": product,

                "quantity": quantity,

            })

            if random.random() < 0.25:

                new_quantity = quantity + 1

                update = CartEvent(

                    user_id=user.id,

                    product_id=product.id,

                    event_type="updated",

                    quantity=new_quantity,

                    cart_id=cart_id,

                    session_id=session_id,

                )

                self.db.add(update)

                cart_products[-1]["quantity"] = new_quantity

            if random.random() < 0.10:

                remove = CartEvent(

                    user_id=user.id,

                    product_id=product.id,

                    event_type="removed",

                    quantity=cart_products[-1]["quantity"],

                    cart_id=cart_id,

                    session_id=session_id,

                )

                self.db.add(remove)

                cart_products.pop()

        return cart_products
    def generate_order_number(self):

        return (
            "ORD-"
            + uuid.uuid4().hex[:12].upper()
        )
  
    def simulate_order(
        self,
        user,
        session_id,
        cart_products,
    ):

        if not cart_products:
            return []

        if random.random() > CART_TO_ORDER:
            return []

        purchased = []

        order = Order(

            user_id=user.id,

            order_number=self.generate_order_number(),

            status="delivered",

            payment_status="paid",

            payment_method=random.choice([

                "UPI",

                "Credit Card",

                "Debit Card",

                "Net Banking",

                "Cash on Delivery",

            ]),

            total_amount=Decimal("0.00"),

            currency="INR",

            shipping_full_name=user.full_name,

            shipping_phone=user.phone,

            shipping_address_line="Synthetic Address",

            shipping_city=user.city,

            shipping_state=user.city,

            shipping_postal_code=str(random.randint(100000,999999)),

            shipping_country=user.country,

        )

        self.db.add(order)

        self.db.flush()

        total_amount = Decimal("0.00")

        for item in cart_products:

            product = item["product"]

            quantity = item["quantity"]

            line_total = Decimal(product.price) * quantity

            order_item = OrderItem(

                order_id=order.id,

                product_id=product.id,

                quantity=quantity,

                unit_price=product.price,

                line_total=line_total,

            )

            self.db.add(order_item)

            total_amount += line_total

            purchased.append(product)

            purchase_event = CartEvent(

                user_id=user.id,

                product_id=product.id,

                event_type="purchased",

                quantity=quantity,

                cart_id=user.active_cart_id,

                session_id=session_id,

            )

            self.db.add(purchase_event)

        order.total_amount = total_amount

        return purchased
    
    def simulate_rating(
        self,
        user,
        purchased_products,
    ):

        for product in purchased_products:

            if random.random() > RATING_PROBABILITY:
                continue

            existing = (

                self.db.query(RatingReview)

                .filter(

                    RatingReview.user_id == user.id,

                    RatingReview.product_id == product.id,

                )

                .first()

            )

            if existing:
                continue

            rating = round(float(product.rating or 4))

            rating = max(

                1,

                min(

                    5,

                    rating + random.choice([-1,0,0,0,1])

                )

            )

            title, review = random.choice(

                REVIEWS[rating]

            )

            rr = RatingReview(

                user_id=user.id,

                product_id=product.id,

                rating=rating,

                review_title=title,

                review_text=review,

                is_verified_purchase=True,

            )

            self.db.add(rr)

    def update_product_statistics(self):

        print("=" * 70)
        print("UPDATING PRODUCT STATISTICS")
        print("=" * 70)

        # ------------------------------------------
        # Fetch statistics for all products together
        # ------------------------------------------

        statistics = (

            self.db.query(

                RatingReview.product_id,

                func.avg(RatingReview.rating).label("avg_rating"),

                func.count(RatingReview.id).label("review_count"),

            )

            .group_by(RatingReview.product_id)

            .all()

        )

        print(f"Statistics found for {len(statistics)} products.")

        # ------------------------------------------
        # Convert to dictionary
        # ------------------------------------------

        stats_lookup = {

            row.product_id: (

                round(float(row.avg_rating), 1),

                row.review_count,

            )

            for row in statistics

        }

        # ------------------------------------------
        # Update every product
        # ------------------------------------------

        products = self.db.query(Product).all()

        updated = 0

        for product in products:

            stats = stats_lookup.get(product.id)

            if not stats:
                continue

            product.rating = stats[0]
            product.review_count = stats[1]

            updated += 1

        self.db.commit()

        print(f"Updated {updated} products.")