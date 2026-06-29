from __future__ import annotations

from sqlalchemy import asc, desc, or_
from sqlalchemy.orm import Session

from database.models import Product


class ProductService:

    def __init__(self, db: Session):
        self.db = db

    def get_all_products(self):
        return (
            self.db.query(Product)
            .filter(Product.is_active == True)
            .all()
        )

    def get_product(self, product_id: int):
        return (
            self.db.query(Product)
            .filter(
                Product.id == product_id,
                Product.is_active == True,
            )
            .first()
        )

    def search_products(
        self,
        keyword: str = "",
        category: str | None = None,
        brand: str | None = None,
        sort_by: str = "name",
    ):

        query = self.db.query(Product).filter(
            Product.is_active == True
        )

        if keyword:

            query = query.filter(
                or_(
                    Product.name.ilike(f"%{keyword}%"),
                    Product.description.ilike(f"%{keyword}%"),
                )
            )

        if category:
            query = query.filter(Product.category == category)

        if brand:
            query = query.filter(Product.brand == brand)

        if sort_by == "price_low":
            query = query.order_by(asc(Product.price))

        elif sort_by == "price_high":
            query = query.order_by(desc(Product.price))

        elif sort_by == "rating":
            query = query.order_by(desc(Product.rating))

        else:
            query = query.order_by(Product.name)

        return query.all()

    def get_categories(self):

        rows = (
            self.db.query(Product.category)
            .distinct()
            .order_by(Product.category)
            .all()
        )

        return [r[0] for r in rows]

    def get_brands(self):

        rows = (
            self.db.query(Product.brand)
            .distinct()
            .order_by(Product.brand)
            .all()
        )

        return [r[0] for r in rows if r[0]]
    
    def get_related_products(self, product_id: int, limit: int = 4):

        current = self.get_product(product_id)

        if current is None:
            return []

        return (
            self.db.query(Product)
            .filter(
                Product.category == current.category,
                Product.id != product_id,
                Product.is_active == True
            )
            .limit(limit)
            .all()
        )