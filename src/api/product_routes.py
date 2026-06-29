from __future__ import annotations

from flask import Blueprint, jsonify, request

from database.database import SessionLocal
from services.product_service import ProductService

product_blueprint = Blueprint(
    "products",
    __name__,
    url_prefix="/products"
)


@product_blueprint.get("/")
def get_products():

    keyword = request.args.get("search", "")
    category = request.args.get("category")
    brand = request.args.get("brand")
    sort_by = request.args.get("sort", "name")

    with SessionLocal() as db:

        service = ProductService(db)

        products = service.search_products(
            keyword=keyword,
            category=category,
            brand=brand,
            sort_by=sort_by,
        )

        return jsonify(
            [
                {
                    "product_id": p.id,
                    "sku": p.sku,
                    "product_name": p.name,
                    "description": p.description,
                    "category": p.category,
                    "sub_category": p.sub_category,
                    "brand": p.brand,
                    "price": float(p.price),
                    "rating": float(p.rating) if p.rating else 0,
                    "image_url": p.image_url,
                    "stock_quantity": p.stock_quantity,
                    "attributes": p.attributes,
                }
                for p in products
            ]
        )


@product_blueprint.get("/categories")
def categories():

    with SessionLocal() as db:

        service = ProductService(db)

        return jsonify(service.get_categories())


@product_blueprint.get("/brands")
def brands():

    with SessionLocal() as db:

        service = ProductService(db)

        return jsonify(service.get_brands())


@product_blueprint.get("/<int:product_id>")
def product_details(product_id):

    with SessionLocal() as db:

        service = ProductService(db)

        product = service.get_product(product_id)

        if product is None:

            return jsonify(
                {"message": "Product not found"}
            ), 404

        return jsonify(
            {
                "product_id": product.id,
                "sku": product.sku,
                "product_name": product.name,
                "description": product.description,
                "category": product.category,
                "sub_category": product.sub_category,
                "brand": product.brand,
                "price": float(product.price),
                "rating": float(product.rating) if product.rating else 0,
                "image_url": product.image_url,
                "stock_quantity": product.stock_quantity,
                "attributes": product.attributes,
            }
        )
@product_blueprint.get("/<int:product_id>/related")
def related_products(product_id):

    with SessionLocal() as db:

        service = ProductService(db)

        products = service.get_related_products(product_id)

        return jsonify(
            [
                {
                    "product_id": p.id,
                    "product_name": p.name,
                    "price": float(p.price),
                    "brand": p.brand,
                    "image_url": p.image_url,
                    "rating": float(p.rating) if p.rating else 0,
                }
                for p in products
            ]
        )