from collections import defaultdict

from sqlalchemy.orm import Session

from database.models import Product

from recommendation.frequently_bought_together.transaction_loader import (
    TransactionLoader,
)

from recommendation.frequently_bought_together.apriori_engine import (
    AprioriEngine,
)


class FrequentlyBoughtService:

    def __init__(self, db: Session):

        self.db = db

        print("Loading transactions...")

        transactions = TransactionLoader.load(db)

        print(f"Transactions Loaded : {len(transactions)}")

        self.engine = AprioriEngine()

        self.rules = self.engine.fit(transactions)

        print(f"Rules Generated : {len(self.rules)}")

        print("Loading products...")

        self.product_lookup = {
            product.id: product
            for product in (
                db.query(Product)
                .filter(Product.is_active == True)
                .all()
            )
        }

        print(f"Products Loaded : {len(self.product_lookup)}")

        print("Building Rule Index...")

        self.rule_index = defaultdict(list)

        for _, rule in self.rules.iterrows():

            for product_id in rule["antecedents"]:

                self.rule_index[product_id].append(rule)

        print(
            f"Rule Index Built for {len(self.rule_index)} products."
        )

    def recommend(
        self,
        product_id: int,
        top_n: int = 8,
    ):

        source_product = self.product_lookup.get(product_id)

        if source_product is None:
            return []

        recommendations = []

        added_products = set()

        rules = self.rule_index.get(product_id, [])
        print("Products in rule index:")
        print(f"Products with rules: {len(self.rule_index)}")

        for product_id in self.rule_index.keys():
            product = self.product_lookup.get(product_id)
            print(
                product_id,
                product.name,
                "|",
                product.category,
                "| Rules:",
                len(self.rule_index[product_id])
            )
        print(f"Rules found: {len(rules)}")
        for rule in rules:
            print(
                rule["support"],
                rule["confidence"],
                rule["lift"],
                   )
            # Filter weak rules
            if rule["support"] < 0.001:
                continue

            if rule["confidence"] < 0.20:
                continue

            if rule["lift"] < 1.10:
                continue

            for recommended_product in rule["consequents"]:
                
                if recommended_product == product_id:
                    continue

                if recommended_product in added_products:
                    continue

                product = self.product_lookup.get(
                    recommended_product
                )

                if product is None:
                    continue

                print("=" * 60)
                print("Source Category:", source_product.category)
                print("Recommended Category:", product.category)

                if not product.is_active:
                    continue
                print(
                    f"Source: {source_product.category} | "
                    f"Recommended: {product.category}"
                )
                # Recommend only within the same category
                #if product.category != source_product.category:
                    #continue

                score = (
                    rule["confidence"] * 0.50
                    + rule["lift"] * 0.20
                    + rule["support"] * 0.30
                )

                if (
                    product.sub_category
                    == source_product.sub_category
                ):
                    score += 0.15

                if product.brand == source_product.brand:
                    score += 0.10

                recommendations.append(
                    {
                        "product_id": product.id,
                        "product_name": product.name,
                        "brand": product.brand,
                        "category": product.category,
                        "sub_category": product.sub_category,
                        "price": float(product.price),
                        "rating": float(product.rating or 0),
                        "image_urls": product.image_urls,
                        "support": round(
                            float(rule["support"]),
                            4,
                        ),
                        "confidence": round(
                            float(rule["confidence"]),
                            4,
                        ),
                        "lift": round(
                            float(rule["lift"]),
                            4,
                        ),
                        "score": round(score, 4),
                    }
                )

                added_products.add(recommended_product)

        recommendations.sort(
            key=lambda recommendation: recommendation["score"],
            reverse=True,
        )

        return recommendations[:top_n]