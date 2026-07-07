from __future__ import annotations

from typing import Any, Mapping

from flask import Blueprint, jsonify, request

from database.database import SessionLocal
from services.product_service import ProductService
from services.product_view_service import ProductViewService
from services.review_service import ReviewService
from services.shopping_service import ShoppingActionError, ShoppingService


product_blueprint = Blueprint(
    "products",
    __name__,
    url_prefix="/products",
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
                "product_id": product.id,
                "sku": product.sku,
                "product_name": product.name,
                "description": product.description,
                "category": product.category,
                "sub_category": product.sub_category,
                "category_path": product.category_path,
                "brand": product.brand,
                "price": float(product.price),
                "rating": float(product.rating) if product.rating else 0,
                "review_count": product.review_count,
                "image_urls": product.image_urls,
                "stock_quantity": product.stock_quantity,
                "attributes": product.attributes,
                "product_url": product.product_url,
            }
            for product in products
        ]
    )


@product_blueprint.get("/categories")
def categories():
    with SessionLocal() as db:
        service = ProductService(db)
        category_items = service.get_categories()

    return jsonify(category_items)


@product_blueprint.get("/brands")
def brands():
    with SessionLocal() as db:
        service = ProductService(db)
        brand_items = service.get_brands()

    return jsonify(brand_items)


@product_blueprint.get("/<int:product_id>")
def product_details(product_id: int):
    with SessionLocal() as db:
        service = ProductService(db)
        product = service.get_product(product_id)

    if product is None:
        return jsonify({"message": "Product not found"}), 404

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
            "image_urls": product.image_urls,
            "stock_quantity": product.stock_quantity,
            "attributes": product.attributes,
            "category_path": product.category_path,
            "review_count": product.review_count,
            "product_url": product.product_url,
        }
    )


@product_blueprint.get("/<int:product_id>/related")
def related_products(product_id: int):
    with SessionLocal() as db:
        service = ProductService(db)
        products = service.get_related_products(product_id)

    return jsonify(
        [
            {
                "product_id": product.id,
                "product_name": product.name,
                "price": float(product.price),
                "brand": product.brand,
                "image_urls": product.image_urls,
                "rating": float(product.rating) if product.rating else 0,
            }
            for product in products
        ]
    )


@product_blueprint.get("/<int:product_id>/reviews")
def product_reviews(product_id: int):
    try:
        with SessionLocal() as db:
            reviews = ReviewService(db).get_product_reviews(product_id=product_id)
    except ShoppingActionError as exc:
        return jsonify({"message": exc.message}), exc.status_code

    return jsonify(
        {
            "message": "Reviews loaded successfully.",
            "reviews": reviews,
            "count": len(reviews),
        }
    )


@product_blueprint.post("/<int:product_id>/reviews")
def submit_product_review(product_id: int):
    payload = _get_request_payload()

    try:
        with SessionLocal() as db:
            review, created = ReviewService(db).submit_review(
                user_id=_required_positive_int(payload, "user_id"),
                product_id=product_id,
                rating=_required_rating(payload, "rating"),
                review_title=_optional_string(payload.get("review_title")),
                review_text=_optional_string(payload.get("review_text")),
            )
    except ShoppingActionError as exc:
        return jsonify({"message": exc.message}), exc.status_code
    except ValueError as exc:
        return jsonify({"message": str(exc)}), 400

    return jsonify(
        {
            "message": "Review submitted successfully." if created else "Review updated successfully.",
            "review": review,
            "created": created,
        }
    ), 201 if created else 200


@product_blueprint.post("/view")
def log_product_view():
    payload = _get_request_payload()

    try:
        user_id = _required_positive_int(payload, "user_id")
        product_id = _required_positive_int(payload, "product_id")
    except ValueError as exc:
        return jsonify({"message": str(exc)}), 400

    with SessionLocal() as db:
        service = ProductViewService(db)
        service.log_view(
            user_id=user_id,
            product_id=product_id,
            session_id=_optional_string(payload.get("session_id")),
            source=_optional_string(payload.get("source")) or "Product Details",
        )

    return jsonify({"message": "View recorded"})


@product_blueprint.post("/wishlist")
def add_to_wishlist():
    payload = _get_request_payload()

    try:
        with SessionLocal() as db:
            wishlist_item, created = ShoppingService(db).add_to_wishlist(
                user_id=_required_positive_int(payload, "user_id"),
                product_id=_required_positive_int(payload, "product_id"),
            )
    except ShoppingActionError as exc:
        return jsonify({"message": exc.message}), exc.status_code
    except ValueError as exc:
        return jsonify({"message": str(exc)}), 400

    status_code = 201 if created else 200
    message = "Product added to wishlist." if created else "Product is already in wishlist."
    return jsonify(
        {
            "message": message,
            "wishlist_id": wishlist_item.id,
            "product_id": wishlist_item.product_id,
            "user_id": wishlist_item.user_id,
            "created": created,
        }
    ), status_code


@product_blueprint.get("/wishlist/<int:user_id>")
def wishlist_items(user_id: int):
    try:
        with SessionLocal() as db:
            items = ShoppingService(db).get_wishlist_items(user_id=user_id)
    except ShoppingActionError as exc:
        return jsonify({"message": exc.message}), exc.status_code

    return jsonify(
        {
            "message": "Wishlist loaded successfully.",
            "items": items,
            "count": len(items),
        }
    )


@product_blueprint.post("/wishlist/remove")
def remove_wishlist_item():
    payload = _get_request_payload()

    try:
        with SessionLocal() as db:
            ShoppingService(db).remove_from_wishlist(
                user_id=_required_positive_int(payload, "user_id"),
                product_id=_required_positive_int(payload, "product_id"),
            )
    except ShoppingActionError as exc:
        return jsonify({"message": exc.message}), exc.status_code
    except ValueError as exc:
        return jsonify({"message": str(exc)}), 400

    return jsonify({"message": "Product removed from wishlist."}), 200


@product_blueprint.post("/cart")
def add_to_cart():
    payload = _get_request_payload()

    try:
        with SessionLocal() as db:
            cart_event = ShoppingService(db).add_to_cart(
                user_id=_required_positive_int(payload, "user_id"),
                product_id=_required_positive_int(payload, "product_id"),
                quantity=_optional_positive_int(
                    payload.get("quantity"),
                    field_name="quantity",
                    default=1,
                ),
                cart_id=_optional_string(payload.get("cart_id")),
                session_id=_optional_string(payload.get("session_id")),
            )
    except ShoppingActionError as exc:
        return jsonify({"message": exc.message}), exc.status_code
    except ValueError as exc:
        return jsonify({"message": str(exc)}), 400

    return jsonify(
        {
            "message": "Product added to cart.",
            "cart_event_id": cart_event.id,
            "product_id": cart_event.product_id,
            "user_id": cart_event.user_id,
            "quantity": cart_event.quantity,
            "cart_id": cart_event.cart_id,
            "session_id": cart_event.session_id,
        }
    ), 201


@product_blueprint.get("/cart/<int:user_id>")
def cart_items(user_id: int):
    try:
        with SessionLocal() as db:
            cart_state = ShoppingService(db).get_cart_items(
                user_id=user_id,
                cart_id=_optional_string(request.args.get("cart_id")),
                session_id=_optional_string(request.args.get("session_id")),
            )
    except ShoppingActionError as exc:
        return jsonify({"message": exc.message}), exc.status_code

    return jsonify(
        {
            "message": "Cart loaded successfully.",
            **cart_state,
        }
    )


@product_blueprint.post("/cart/update")
def update_cart_quantity():
    payload = _get_request_payload()

    try:
        with SessionLocal() as db:
            cart_event = ShoppingService(db).update_cart_quantity(
                user_id=_required_positive_int(payload, "user_id"),
                product_id=_required_positive_int(payload, "product_id"),
                quantity=_required_positive_int(payload, "quantity"),
                cart_id=_optional_string(payload.get("cart_id")),
                session_id=_optional_string(payload.get("session_id")),
            )
    except ShoppingActionError as exc:
        return jsonify({"message": exc.message}), exc.status_code
    except ValueError as exc:
        return jsonify({"message": str(exc)}), 400

    return jsonify(
        {
            "message": "Cart quantity updated.",
            "cart_event_id": cart_event.id,
            "product_id": cart_event.product_id,
            "quantity": cart_event.quantity,
        }
    ), 200


@product_blueprint.post("/cart/remove")
def remove_cart_item():
    payload = _get_request_payload()

    try:
        with SessionLocal() as db:
            cart_event = ShoppingService(db).remove_from_cart(
                user_id=_required_positive_int(payload, "user_id"),
                product_id=_required_positive_int(payload, "product_id"),
                cart_id=_optional_string(payload.get("cart_id")),
                session_id=_optional_string(payload.get("session_id")),
            )
    except ShoppingActionError as exc:
        return jsonify({"message": exc.message}), exc.status_code
    except ValueError as exc:
        return jsonify({"message": str(exc)}), 400

    return jsonify(
        {
            "message": "Product removed from cart.",
            "cart_event_id": cart_event.id,
            "product_id": cart_event.product_id,
        }
    ), 200


def _get_request_payload() -> Mapping[str, Any]:
    if not request.is_json:
        return {}

    payload = request.get_json(silent=True) or {}
    if isinstance(payload, Mapping):
        return payload

    return {}


def _required_positive_int(payload: Mapping[str, Any], field_name: str) -> int:
    return _optional_positive_int(
        payload.get(field_name),
        field_name=field_name,
    )


def _optional_positive_int(
    value: Any,
    *,
    field_name: str = "value",
    default: int | None = None,
) -> int:
    if value is None:
        if default is not None:
            return default
        raise ValueError(f"{field_name} is required.")

    try:
        parsed_value = int(value)
    except (TypeError, ValueError):
        raise ValueError(f"{field_name} must be a positive integer.") from None

    if parsed_value <= 0:
        raise ValueError(f"{field_name} must be a positive integer.")

    return parsed_value


def _required_rating(payload: Mapping[str, Any], field_name: str) -> int:
    rating = _required_positive_int(payload, field_name)
    if rating > 5:
        raise ValueError(f"{field_name} must be between 1 and 5.")
    return rating


def _optional_string(value: Any) -> str | None:
    if value is None:
        return None

    cleaned_value = str(value).strip()
    return cleaned_value or None
