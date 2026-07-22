from __future__ import annotations

from database.models import Product


class ProductFeatureBuilder:
    """
    Builds weighted text features for TF-IDF.
    """

    @staticmethod
    def build(product: Product) -> str:
        features: list[str] = []

        # Product name (highest importance)
        if product.name:
            features.extend([product.name] * 3)

        # Category
        if product.category:
            features.extend([product.category] * 2)

        # Sub-category
        if product.sub_category:
            features.extend([product.sub_category] * 2)

        # Brand
        if product.brand:
            features.extend([product.brand] * 2)

        # Description
        if product.description:
            features.append(product.description)

        # Category path
        if product.category_path:
            for item in product.category_path:
                features.append(str(item))

        # Product attributes
        if product.attributes:
            for key, value in product.attributes.items():
                features.append(str(key))
                features.append(str(value))

        return " ".join(features).lower()

    @staticmethod
    def build_many(products: list[Product]) -> list[str]:
        return [
            ProductFeatureBuilder.build(product)
            for product in products
        ]