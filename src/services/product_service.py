from __future__ import annotations

from sqlalchemy import asc, desc, or_
from sqlalchemy.orm import Session

from database.models import Product


class ProductService:

    def __init__(self, db: Session):
        self.db = db

    def get_all_products(
    self,
    page: int = 1,
    page_size: int = 20
    ):

        return (
            self.db.query(Product)
            .filter(Product.is_active == True)
            .offset((page - 1) * page_size)
            .limit(page_size)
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
                    Product.brand.ilike(f"%{keyword}%")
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
    
    def get_related_products(
    self,
    product_id,
    limit=4
):

        current = self.get_product(product_id)

        if current is None:
            return []

        return (
            self.db.query(Product)
            .filter(
                Product.category == current.category,
                Product.sub_category == current.sub_category,
                Product.id != product_id,
                Product.is_active == True
            )
            .order_by(desc(Product.rating))
            .limit(limit)
            .all()
        )
    def get_product_count(self):

        return (
            self.db.query(Product)
            .filter(Product.is_active == True)
            .count()
        )
    
    def get_new_arrivals(
    self,
    limit=20
):

        return (
            self.db.query(Product)
            .filter(Product.is_active == True)
            .order_by(desc(Product.created_at))
            .limit(limit)
            .all()
        )
    
    def get_top_rated(
    self,
    limit=20
):

        return (
            self.db.query(Product)
            .filter(Product.is_active == True)
            .order_by(desc(Product.rating))
            .limit(limit)
            .all()
        )
    
    def get_products_by_price(
    self,
    minimum,
    maximum
):

        return (
            self.db.query(Product)
            .filter(
                Product.price >= minimum,
                Product.price <= maximum,
                Product.is_active == True
            )
            .all()
    )