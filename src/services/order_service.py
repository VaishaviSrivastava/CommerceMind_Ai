from __future__ import annotations

from decimal import Decimal
from uuid import uuid4

from sqlalchemy.orm import Session, selectinload

from database.models import CartEvent, Order, OrderItem, Product, User
from services.shopping_service import ShoppingActionError, ShoppingService
from uuid import uuid4

class OrderService:
    def __init__(self, db: Session) -> None:
        self.db = db

    def create_order_from_cart(
        self,
        *,
        user_id: int,
        cart_id: str | None = None,
        session_id: str | None = None,
        currency: str = "INR",
        payment_method: str,
        shipping_full_name: str,
        shipping_phone: str,
        shipping_address_line: str,
        shipping_city: str,
        shipping_state: str,
        shipping_postal_code: str,
        shipping_country: str,
    ) -> dict[str, object]:
        self._require_user(user_id)
        order_details = self._normalize_order_details(
            payment_method=payment_method,
            shipping_full_name=shipping_full_name,
            shipping_phone=shipping_phone,
            shipping_address_line=shipping_address_line,
            shipping_city=shipping_city,
            shipping_state=shipping_state,
            shipping_postal_code=shipping_postal_code,
            shipping_country=shipping_country,
        )

        shopping_service = ShoppingService(self.db)
        cart_state = shopping_service.get_cart_items(
            user_id=user_id,
            cart_id=cart_id,
            session_id=session_id,
        )
        cart_items = cart_state["items"]
        if not cart_items:
            raise ShoppingActionError("Your cart is empty.", status_code=400)

        product_ids = [int(item["product_id"]) for item in cart_items]
        products = {
            product.id: product
            for product in (
                self.db.query(Product)
                .filter(Product.id.in_(product_ids))
                .all()
            )
        }

        line_items: list[dict[str, object]] = []
        for item in cart_items:
            product_id = int(item["product_id"])
            quantity = int(item["quantity"])
            product = products.get(product_id)
            if product is None:
                raise ShoppingActionError(
                    "One of the products in your cart is no longer available.",
                    status_code=404,
                )
            line_items.append(self._build_line_item(product=product, quantity=quantity))
        user = self._require_user(user_id)

        user = self._require_user(user_id)

        if user.active_cart_id:
            cart_id = user.active_cart_id
        return self._create_order(
            user_id=user_id,
            currency=currency,
            cart_id=cart_id,
            session_id=session_id,
            remove_items_from_cart=True,
            line_items=line_items,
            **order_details,
        )

    def create_order_for_product(
        self,
        *,
        user_id: int,
        product_id: int,
        quantity: int,
        session_id: str | None = None,
        currency: str = "INR",
        payment_method: str,
        shipping_full_name: str,
        shipping_phone: str,
        shipping_address_line: str,
        shipping_city: str,
        shipping_state: str,
        shipping_postal_code: str,
        shipping_country: str,
    ) -> dict[str, object]:
        self._require_user(user_id)
        if quantity <= 0:
            raise ShoppingActionError("quantity must be greater than zero.", status_code=400)

        order_details = self._normalize_order_details(
            payment_method=payment_method,
            shipping_full_name=shipping_full_name,
            shipping_phone=shipping_phone,
            shipping_address_line=shipping_address_line,
            shipping_city=shipping_city,
            shipping_state=shipping_state,
            shipping_postal_code=shipping_postal_code,
            shipping_country=shipping_country,
        )
        product = self._require_product(product_id)
        line_items = [self._build_line_item(product=product, quantity=quantity)]

        return self._create_order(
            user_id=user_id,
            currency=currency,
            session_id=session_id,
            remove_items_from_cart=False,
            line_items=line_items,
            **order_details,
        )

    def get_order_history(self, *, user_id: int) -> list[dict[str, object]]:
        self._require_user(user_id)

        orders = (
            self.db.query(Order)
            .options(
                selectinload(Order.items).selectinload(OrderItem.product),
            )
            .filter(Order.user_id == user_id)
            .order_by(Order.order_date.desc(), Order.created_at.desc())
            .all()
        )

        return [self.serialize_order(order) for order in orders]

    def has_purchased_product(self, *, user_id: int, product_id: int) -> bool:
        self._require_user(user_id)

        order_item = (
            self.db.query(OrderItem)
            .join(Order, OrderItem.order_id == Order.id)
            .filter(
                Order.user_id == user_id,
                OrderItem.product_id == product_id,
            )
            .first()
        )
        return order_item is not None

    def serialize_order(self, order: Order) -> dict[str, object]:
        items = []
        for item in order.items:
            product = item.product
            items.append(
                {
                    "order_item_id": item.id,
                    "product_id": item.product_id,
                    "product_name": product.name if product else "Unknown product",
                    "brand": product.brand if product else None,
                    "image_urls": product.image_urls if product else [],
                    "quantity": item.quantity,
                    "unit_price": float(item.unit_price),
                    "line_total": float(item.line_total),
                }
            )

        return {
            "order_id": order.id,
            "order_number": order.order_number,
            "order_date": order.order_date.isoformat() if order.order_date else None,
            "status": order.status,
            "payment_status": order.payment_status,
            "payment_method": order.payment_method,
            "currency": order.currency,
            "total_amount": float(order.total_amount),
            "shipping_address": {
                "full_name": order.shipping_full_name,
                "phone": order.shipping_phone,
                "address_line": order.shipping_address_line,
                "city": order.shipping_city,
                "state": order.shipping_state,
                "postal_code": order.shipping_postal_code,
                "country": order.shipping_country,
            },
            "items": items,
        }

    def _generate_order_number(self, user_id: int) -> str:
        return f"CM-{user_id}-{uuid4().hex[:10].upper()}"

    def _build_line_item(self, *, product: Product, quantity: int) -> dict[str, object]:
        if not product.is_active:
            raise ShoppingActionError("Product not found.", status_code=404)
        if quantity <= 0:
            raise ShoppingActionError("Quantity must be greater than zero.", status_code=400)
        if product.stock_quantity < quantity:
            raise ShoppingActionError(
                f"Only {product.stock_quantity} units are available for {product.name}.",
                status_code=409,
            )

        unit_price = Decimal(str(product.price))
        line_total = unit_price * quantity
        return {
            "product": product,
            "quantity": quantity,
            "unit_price": unit_price,
            "line_total": line_total,
        }

    def _create_order(
        self,
        *,
        user_id: int,
        payment_method: str,
        shipping_full_name: str,
        shipping_phone: str,
        shipping_address_line: str,
        shipping_city: str,
        shipping_state: str,
        shipping_postal_code: str,
        shipping_country: str,
        line_items: list[dict[str, object]],
        currency: str = "INR",
        cart_id: str | None = None,
        session_id: str | None = None,
        remove_items_from_cart: bool,
    ) -> dict[str, object]:
        total_amount = sum(
            (Decimal(str(line_item["line_total"])) for line_item in line_items),
            Decimal("0.00"),
        )
        normalized_currency = self._normalize_currency(currency)

        order = Order(
            user_id=user_id,
            order_number=self._generate_order_number(user_id),
            status="placed",
            payment_status=self._resolve_payment_status(payment_method),
            payment_method=payment_method,
            total_amount=total_amount,
            currency=normalized_currency,
            shipping_full_name=shipping_full_name,
            shipping_phone=shipping_phone,
            shipping_address_line=shipping_address_line,
            shipping_city=shipping_city,
            shipping_state=shipping_state,
            shipping_postal_code=shipping_postal_code,
            shipping_country=shipping_country,
        )
        self.db.add(order)
        self.db.flush()

        for line_item in line_items:
            product = line_item["product"]
            quantity = int(line_item["quantity"])
            unit_price = Decimal(str(line_item["unit_price"]))
            line_total = Decimal(str(line_item["line_total"]))

            self.db.add(
                OrderItem(
                    order_id=order.id,
                    product_id=product.id,
                    quantity=quantity,
                    unit_price=unit_price,
                    line_total=line_total,
                )
            )
            product.stock_quantity -= quantity

            if remove_items_from_cart:
                self.db.add(
                    CartEvent(
                        user_id=user_id,
                        product_id=product.id,
                        event_type="removed_from_cart",
                        quantity=quantity,
                        cart_id=(cart_id or "").strip() or None,
                        session_id=(session_id or "").strip() or None,
                    )
                )

        self.db.commit()
       
        

        # Create a new active cart for future shopping
        user = self.db.get(User, user_id)

        if user:
            user.active_cart_id = (
                f"streamlit-cart-{user_id}-{uuid4().hex[:12]}"
            )
            self.db.commit()

        created_order = (
            self.db.query(Order)
            .options(selectinload(Order.items).selectinload(OrderItem.product))
            .filter(Order.id == order.id)
            .first()
        )
        if created_order is None:
            raise ShoppingActionError(
                "Order could not be loaded after checkout.",
                status_code=500,
            )

        return self.serialize_order(created_order)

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

    def _normalize_order_details(
        self,
        *,
        payment_method: str,
        shipping_full_name: str,
        shipping_phone: str,
        shipping_address_line: str,
        shipping_city: str,
        shipping_state: str,
        shipping_postal_code: str,
        shipping_country: str,
    ) -> dict[str, str]:
        return {
            "payment_method": self._normalize_required_text(payment_method, "payment_method"),
            "shipping_full_name": self._normalize_required_text(
                shipping_full_name,
                "shipping_full_name",
            ),
            "shipping_phone": self._normalize_required_text(
                shipping_phone,
                "shipping_phone",
            ),
            "shipping_address_line": self._normalize_required_text(
                shipping_address_line,
                "shipping_address_line",
            ),
            "shipping_city": self._normalize_required_text(
                shipping_city,
                "shipping_city",
            ),
            "shipping_state": self._normalize_required_text(
                shipping_state,
                "shipping_state",
            ),
            "shipping_postal_code": self._normalize_required_text(
                shipping_postal_code,
                "shipping_postal_code",
            ),
            "shipping_country": self._normalize_required_text(
                shipping_country,
                "shipping_country",
            ),
        }

    def _normalize_required_text(self, value: str, field_name: str) -> str:
        normalized_value = str(value or "").strip()
        if not normalized_value:
            raise ShoppingActionError(f"{field_name} is required.", status_code=400)
        return normalized_value

    def _normalize_currency(self, currency: str) -> str:
        normalized_currency = str(currency or "").strip().upper()
        return normalized_currency[:3] or "INR"

    def _resolve_payment_status(self, payment_method: str) -> str:
        if payment_method.lower() == "cash on delivery":
            return "pending"
        return "paid"
