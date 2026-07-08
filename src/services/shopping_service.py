from __future__ import annotations

from decimal import Decimal

from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from database.models import CartEvent, Product, User, Wishlist


class ShoppingActionError(Exception):
    def __init__(self, message: str, status_code: int = 400) -> None:
        super().__init__(message)
        self.message = message
        self.status_code = status_code


class ShoppingService:
    def __init__(self, db: Session) -> None:
        self.db = db

    def add_to_wishlist(self, *, user_id: int, product_id: int) -> tuple[Wishlist, bool]:
        self._require_user(user_id)
        self._require_product(product_id)

        existing_wishlist_item = (
            self.db.query(Wishlist)
            .filter(
                Wishlist.user_id == user_id,
                Wishlist.product_id == product_id,
            )
            .first()
        )
        if existing_wishlist_item is not None:
            return existing_wishlist_item, False

        wishlist_item = Wishlist(
            user_id=user_id,
            product_id=product_id,
        )
        self.db.add(wishlist_item)

        try:
            self.db.commit()
        except IntegrityError:
            self.db.rollback()
            existing_wishlist_item = (
                self.db.query(Wishlist)
                .filter(
                    Wishlist.user_id == user_id,
                    Wishlist.product_id == product_id,
                )
                .first()
            )
            if existing_wishlist_item is not None:
                return existing_wishlist_item, False
            raise ShoppingActionError(
                "Could not save this wishlist item right now.",
                status_code=500,
            ) from None

        self.db.refresh(wishlist_item)
        return wishlist_item, True

    def add_to_cart(
        self,
        *,
        user_id: int,
        product_id: int,
        quantity: int = 1,
        cart_id: str | None = None,
        session_id: str | None = None,
    ) -> CartEvent:
        if quantity <= 0:
            raise ShoppingActionError("Quantity must be greater than zero.")

        user=self._require_user(user_id)
        # Use user's active cart if available
        if user.active_cart_id:
            cart_id = user.active_cart_id

        # First product for this user
        elif cart_id:
            user.active_cart_id = cart_id
            self.db.commit()
        product = self._require_product(product_id)

        if product.stock_quantity <= 0:
            raise ShoppingActionError(
                "This product is currently out of stock.",
                status_code=409,
            )

        cart_event = CartEvent(
            user_id=user_id,
            product_id=product_id,
            event_type="added_to_cart",
            quantity=quantity,
            cart_id=(cart_id or "").strip() or None,
            session_id=(session_id or "").strip() or None,
        )
        self.db.add(cart_event)
        self.db.commit()
        self.db.refresh(cart_event)
        return cart_event

    def get_wishlist_items(self, *, user_id: int) -> list[dict[str, object]]:
        self._require_user(user_id)

        wishlist_items = (
            self.db.query(Wishlist, Product)
            .join(Product, Wishlist.product_id == Product.id)
            .filter(
                Wishlist.user_id == user_id,
                Product.is_active == True,
            )
            .order_by(Wishlist.created_at.desc())
            .all()
        )

        return [
            {
                "wishlist_id": wishlist_item.id,
                "product_id": product.id,
                "product_name": product.name,
                "brand": product.brand,
                "price": float(product.price),
                "image_urls": product.image_urls,
                "stock_quantity": product.stock_quantity,
                "added_at": wishlist_item.created_at.isoformat()
                if wishlist_item.created_at
                else None,
            }
            for wishlist_item, product in wishlist_items
        ]
    
    def get_cart_items(
        self,
        *,
        user_id: int,
        cart_id: str | None = None,
        session_id: str | None = None,
    ) -> dict[str, object]:
        user = self._require_user(user_id)

        if user.active_cart_id:
            cart_id = user.active_cart_id
        else:
            user.active_cart_id = cart_id
            self.db.commit()

        normalized_cart_id = self._normalize_context_value(cart_id)
        normalized_session_id = self._normalize_context_value(session_id)

        cart_events_query = (
            self.db.query(CartEvent, Product)
            .join(Product, CartEvent.product_id == Product.id)
            .filter(
                CartEvent.user_id == user_id,
                Product.is_active == True,
            )
        )
        if normalized_cart_id is not None:
            cart_events_query = cart_events_query.filter(CartEvent.cart_id == normalized_cart_id)
        elif normalized_session_id is not None:
            cart_events_query = cart_events_query.filter(
                CartEvent.session_id == normalized_session_id,
            )

        cart_events = (
            cart_events_query
            .order_by(CartEvent.event_time.asc(), CartEvent.created_at.asc())
            .all()
        )

        cart_state: dict[int, dict[str, object]] = {}

        for cart_event, product in cart_events:
            product_state = cart_state.get(product.id)

            if cart_event.event_type == "added_to_cart":
                next_quantity = cart_event.quantity
                if product_state is not None:
                    next_quantity += int(product_state["quantity"])
                cart_state[product.id] = self._build_cart_item(
                    product=product,
                    quantity=next_quantity,
                    last_updated=cart_event.event_time.isoformat()
                    if cart_event.event_time
                    else None,
                )
                continue

            if cart_event.event_type == "quantity_updated":
                cart_state[product.id] = self._build_cart_item(
                    product=product,
                    quantity=cart_event.quantity,
                    last_updated=cart_event.event_time.isoformat()
                    if cart_event.event_time
                    else None,
                )
                continue

            if cart_event.event_type in {"removed_from_cart", "abandoned"}:
                cart_state.pop(product.id, None)

        cart_items = list(cart_state.values())
        total_quantity = sum(int(item["quantity"]) for item in cart_items)
        total_amount = sum(
            Decimal(str(item["price"])) * int(item["quantity"])
            for item in cart_items
        )
        print("Final cart:", cart_state)
        return {
            "items": cart_items,
            "summary": {
                "unique_items": len(cart_items),
                "total_quantity": total_quantity,
                "total_amount": float(total_amount),
            },
        }

    def remove_from_wishlist(self, *, user_id: int, product_id: int) -> None:
        self._require_user(user_id)

        wishlist_item = (
            self.db.query(Wishlist)
            .filter(
                Wishlist.user_id == user_id,
                Wishlist.product_id == product_id,
            )
            .first()
        )
        if wishlist_item is None:
            raise ShoppingActionError(
                "This product is not in the wishlist.",
                status_code=404,
            )

        self.db.delete(wishlist_item)
        self.db.commit()

    def update_cart_quantity(
        self,
        *,
        user_id: int,
        product_id: int,
        quantity: int,
        cart_id: str | None = None,
        session_id: str | None = None,
    ) -> CartEvent:
        if quantity <= 0:
            raise ShoppingActionError("Quantity must be greater than zero.")

        user = self._require_user(user_id)

        if user.active_cart_id:
            cart_id = user.active_cart_id
        product = self._require_product(product_id)
        current_cart_items = self.get_cart_items(
            user_id=user_id,
            cart_id=cart_id,
            session_id=session_id,
        )["items"]
        current_item = next(
            (
                item
                for item in current_cart_items
                if int(item["product_id"]) == product_id
            ),
            None,
        )
        if current_item is None:
            raise ShoppingActionError(
                "This product is not in the cart.",
                status_code=404,
            )

        if product.stock_quantity > 0 and quantity > product.stock_quantity:
            raise ShoppingActionError(
                "Selected quantity is higher than the available stock.",
                status_code=409,
            )

        cart_event = CartEvent(
            user_id=user_id,
            product_id=product_id,
            event_type="quantity_updated",
            quantity=quantity,
            cart_id=(cart_id or "").strip() or None,
            session_id=(session_id or "").strip() or None,
        )
        self.db.add(cart_event)
        self.db.commit()
        self.db.refresh(cart_event)
        return cart_event

    def remove_from_cart(
        self,
        *,
        user_id: int,
        product_id: int,
        cart_id: str | None = None,
        session_id: str | None = None,
    ) -> CartEvent:
        user = self._require_user(user_id)

        if user.active_cart_id:
            cart_id = user.active_cart_id
        self._require_product(product_id)
        current_cart_items = self.get_cart_items(
            user_id=user_id,
            cart_id=cart_id,
            session_id=session_id,
        )["items"]
        current_item = next(
            (
                item
                for item in current_cart_items
                if int(item["product_id"]) == product_id
            ),
            None,
        )
        if current_item is None:
            raise ShoppingActionError(
                "This product is not in the cart.",
                status_code=404,
            )

        cart_event = CartEvent(
            user_id=user_id,
            product_id=product_id,
            event_type="removed_from_cart",
            quantity=int(current_item["quantity"]),
            cart_id=(cart_id or "").strip() or None,
            session_id=(session_id or "").strip() or None,
        )
        self.db.add(cart_event)
        self.db.commit()
        self.db.refresh(cart_event)
        return cart_event

    def _require_user(self, user_id: int) -> User:
        user = self.db.get(User, user_id)
        if user is None or not user.is_active:
            raise ShoppingActionError("User not found.", status_code=404)
        return user

    def _require_product(self, product_id: int) -> Product:
        product = self.db.get(Product, product_id)
        if product is None or not product.is_active:
            raise ShoppingActionError("Product not found.", status_code=404)
        return product

    def _build_cart_item(
        self,
        *,
        product: Product,
        quantity: int,
        last_updated: str | None,
    ) -> dict[str, object]:
        return {
            "product_id": product.id,
            "product_name": product.name,
            "brand": product.brand,
            "price": float(product.price),
            "quantity": quantity,
            "image_urls": product.image_urls,
            "stock_quantity": product.stock_quantity,
            "last_updated": last_updated,
            "line_total": float(Decimal(str(product.price)) * quantity),
        }

    def _normalize_context_value(self, value: str | None) -> str | None:
        if value is None:
            return None

        normalized_value = str(value).strip()
        return normalized_value or None
    