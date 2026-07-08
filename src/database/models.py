from datetime import datetime

from sqlalchemy import (
    JSON,
    Boolean,
    CheckConstraint,
    DateTime,
    ForeignKey,
    Index,
    Integer,
    Numeric,
    String,
    Text,
    UniqueConstraint,
    func,
)
from sqlalchemy.orm import Mapped, mapped_column, relationship

from database.database import Base


class TimestampMixin:
    created_at: Mapped[datetime] = mapped_column(
        DateTime,
        nullable=False,
        server_default=func.now(),
    )
    updated_at: Mapped[datetime] = mapped_column(
        DateTime,
        nullable=False,
        server_default=func.now(),
        onupdate=func.now(),
    )


class User(TimestampMixin, Base):
    __tablename__ = "users"
    active_cart_id: Mapped[str | None] = mapped_column(
    String(128),
    nullable=True,
)
    id: Mapped[int] = mapped_column("user_id", Integer, primary_key=True, autoincrement=True)
    email: Mapped[str] = mapped_column(String(255), nullable=False, unique=True)
    full_name: Mapped[str | None] = mapped_column(String(255))
    password_hash: Mapped[str | None] = mapped_column(String(255))
    age_group: Mapped[str | None] = mapped_column(String(50))
    gender_optional: Mapped[str | None] = mapped_column(String(50))
    phone: Mapped[str | None] = mapped_column(String(32))
    city: Mapped[str | None] = mapped_column(String(120))
    country: Mapped[str | None] = mapped_column(String(120))
    preferred_categories: Mapped[list[str] | None] = mapped_column(JSON)
    price_sensitivity: Mapped[str | None] = mapped_column(String(50))
    is_active: Mapped[bool] = mapped_column(Boolean, nullable=False, default=True)
    

    orders: Mapped[list["Order"]] = relationship(back_populates="user", cascade="all, delete-orphan")
    product_views: Mapped[list["ProductView"]] = relationship(back_populates="user", cascade="all, delete-orphan")
    searches: Mapped[list["Search"]] = relationship(back_populates="user", cascade="all, delete-orphan")
    cart_events: Mapped[list["CartEvent"]] = relationship(back_populates="user", cascade="all, delete-orphan")
    wishlists: Mapped[list["Wishlist"]] = relationship(back_populates="user", cascade="all, delete-orphan")
    ratings_reviews: Mapped[list["RatingReview"]] = relationship(back_populates="user", cascade="all, delete-orphan")
    recommendations: Mapped[list["Recommendation"]] = relationship(back_populates="user", cascade="all, delete-orphan")
    recommendation_feedback: Mapped[list["RecommendationFeedback"]] = relationship(
        back_populates="user",
        cascade="all, delete-orphan",
    )

    __table_args__ = (
        Index("ix_users_email", "email"),
        Index("ix_users_city", "city"),
        Index("ix_users_age_group", "age_group"),
        Index("ix_users_is_active", "is_active"),
    )


class Product(TimestampMixin, Base):
    __tablename__ = "products"

    id: Mapped[int] = mapped_column("product_id", Integer, primary_key=True, autoincrement=True)
    sku: Mapped[str] = mapped_column(String(100), nullable=False, unique=True)
    name: Mapped[str] = mapped_column(
    "product_name",
    Text,
    nullable=False
   )
    description: Mapped[str | None] = mapped_column("product_description", Text)
    category: Mapped[str] = mapped_column(
    String(120),
    nullable=False,
    )

    sub_category: Mapped[str] = mapped_column(
        String(500),
        nullable=False,
    )

    category_path: Mapped[list] = mapped_column(
        JSON,
        nullable=False,
    )
    review_count: Mapped[int] = mapped_column(
    Integer,
    nullable=False,
    default=0,
   )
    product_url: Mapped[str | None] = mapped_column(
    Text
    )
    brand: Mapped[str | None] = mapped_column(String(120))
    price: Mapped[Numeric] = mapped_column(Numeric(10, 2), nullable=False)
    rating: Mapped[Numeric | None] = mapped_column(Numeric(2,1))
    image_urls: Mapped[list] = mapped_column(
    JSON,
    nullable=False
)
    stock_quantity: Mapped[int] = mapped_column(Integer, nullable=False, default=0)
    attributes: Mapped[dict | None] = mapped_column(JSON)
    is_active: Mapped[bool] = mapped_column(Boolean, nullable=False, default=True)

    order_items: Mapped[list["OrderItem"]] = relationship(back_populates="product")
    product_views: Mapped[list["ProductView"]] = relationship(back_populates="product")
    cart_events: Mapped[list["CartEvent"]] = relationship(back_populates="product")
    wishlists: Mapped[list["Wishlist"]] = relationship(back_populates="product")
    ratings_reviews: Mapped[list["RatingReview"]] = relationship(back_populates="product")
    recommendations: Mapped[list["Recommendation"]] = relationship(back_populates="product")
    recommendation_feedback: Mapped[list["RecommendationFeedback"]] = relationship(back_populates="product")

    __table_args__ = (
        CheckConstraint("price >= 0", name="ck_products_price_non_negative"),
        CheckConstraint("rating IS NULL OR (rating >= 0 AND rating <= 5)", name="ck_products_rating_range"),
        CheckConstraint("stock_quantity >= 0", name="ck_products_stock_non_negative"),
        Index("ix_products_sku", "sku"),
        Index("ix_products_category", "category"),
        Index("ix_products_sub_category", "sub_category"),
        Index("ix_products_brand", "brand"),
        Index("ix_products_is_active", "is_active"),
    )


class Order(TimestampMixin, Base):
    __tablename__ = "orders"

    id: Mapped[int] = mapped_column("order_id", Integer, primary_key=True, autoincrement=True)
    user_id: Mapped[int] = mapped_column(ForeignKey("users.user_id", ondelete="CASCADE"), nullable=False)
    order_number: Mapped[str] = mapped_column(String(100), nullable=False, unique=True)
    order_date: Mapped[datetime] = mapped_column(DateTime, nullable=False, server_default=func.now())
    status: Mapped[str] = mapped_column(String(50), nullable=False, default="pending")
    payment_status: Mapped[str] = mapped_column(String(50), nullable=False, default="pending")
    payment_method: Mapped[str | None] = mapped_column(String(50))
    total_amount: Mapped[Numeric] = mapped_column(Numeric(10, 2), nullable=False)
    currency: Mapped[str] = mapped_column(String(3), nullable=False, default="USD")
    shipping_full_name: Mapped[str | None] = mapped_column(String(255))
    shipping_phone: Mapped[str | None] = mapped_column(String(32))
    shipping_address_line: Mapped[str | None] = mapped_column(String(255))
    shipping_city: Mapped[str | None] = mapped_column(String(120))
    shipping_state: Mapped[str | None] = mapped_column(String(120))
    shipping_postal_code: Mapped[str | None] = mapped_column(String(32))
    shipping_country: Mapped[str | None] = mapped_column(String(120))

    user: Mapped["User"] = relationship(back_populates="orders")
    items: Mapped[list["OrderItem"]] = relationship(back_populates="order", cascade="all, delete-orphan")

    __table_args__ = (
        CheckConstraint("total_amount >= 0", name="ck_orders_total_amount_non_negative"),
        Index("ix_orders_user_id", "user_id"),
        Index("ix_orders_order_number", "order_number"),
        Index("ix_orders_status", "status"),
        Index("ix_orders_payment_status", "payment_status"),
        Index("ix_orders_order_date", "order_date"),
        Index("ix_orders_created_at", "created_at"),
    )


class OrderItem(TimestampMixin, Base):
    __tablename__ = "order_items"

    id: Mapped[int] = mapped_column("order_item_id", Integer, primary_key=True, autoincrement=True)
    order_id: Mapped[int] = mapped_column(ForeignKey("orders.order_id", ondelete="CASCADE"), nullable=False)
    product_id: Mapped[int] = mapped_column(ForeignKey("products.product_id", ondelete="RESTRICT"), nullable=False)
    quantity: Mapped[int] = mapped_column(Integer, nullable=False)
    unit_price: Mapped[Numeric] = mapped_column("selling_price", Numeric(10, 2), nullable=False)
    line_total: Mapped[Numeric] = mapped_column(Numeric(10, 2), nullable=False)

    order: Mapped["Order"] = relationship(back_populates="items")
    product: Mapped["Product"] = relationship(back_populates="order_items")

    __table_args__ = (
        CheckConstraint("quantity > 0", name="ck_order_items_quantity_positive"),
        CheckConstraint("selling_price >= 0", name="ck_order_items_selling_price_non_negative"),
        CheckConstraint("line_total >= 0", name="ck_order_items_line_total_non_negative"),
        Index("ix_order_items_order_id", "order_id"),
        Index("ix_order_items_product_id", "product_id"),
    )


class ProductView(TimestampMixin, Base):
    __tablename__ = "product_views"

    id: Mapped[int] = mapped_column("view_id", Integer, primary_key=True, autoincrement=True)
    user_id: Mapped[int | None] = mapped_column(ForeignKey("users.user_id", ondelete="SET NULL"))
    product_id: Mapped[int] = mapped_column(ForeignKey("products.product_id", ondelete="CASCADE"), nullable=False)
    view_time: Mapped[datetime] = mapped_column(DateTime, nullable=False, server_default=func.now())
    session_id: Mapped[str | None] = mapped_column(String(128))
    source: Mapped[str | None] = mapped_column(String(120))

    user: Mapped["User | None"] = relationship(back_populates="product_views")
    product: Mapped["Product"] = relationship(back_populates="product_views")

    __table_args__ = (
        Index("ix_product_views_user_id", "user_id"),
        Index("ix_product_views_product_id", "product_id"),
        Index("ix_product_views_session_id", "session_id"),
        Index("ix_product_views_view_time", "view_time"),
        Index("ix_product_views_created_at", "created_at"),
    )


class Search(TimestampMixin, Base):
    __tablename__ = "searches"

    id: Mapped[int] = mapped_column("search_id", Integer, primary_key=True, autoincrement=True)
    user_id: Mapped[int | None] = mapped_column(ForeignKey("users.user_id", ondelete="SET NULL"))
    query: Mapped[str] = mapped_column("search_query", String(500), nullable=False)
    search_time: Mapped[datetime] = mapped_column(DateTime, nullable=False, server_default=func.now())
    category: Mapped[str | None] = mapped_column(String(120))
    results_count: Mapped[int] = mapped_column(Integer, nullable=False, default=0)
    session_id: Mapped[str | None] = mapped_column(String(128))

    user: Mapped["User | None"] = relationship(back_populates="searches")

    __table_args__ = (
        CheckConstraint("results_count >= 0", name="ck_searches_results_count_non_negative"),
        Index("ix_searches_user_id", "user_id"),
        Index("ix_searches_query", "search_query"),
        Index("ix_searches_search_time", "search_time"),
        Index("ix_searches_category", "category"),
        Index("ix_searches_created_at", "created_at"),
    )


class CartEvent(TimestampMixin, Base):
    __tablename__ = "cart_events"

    id: Mapped[int] = mapped_column("cart_event_id", Integer, primary_key=True, autoincrement=True)
    user_id: Mapped[int | None] = mapped_column(ForeignKey("users.user_id", ondelete="SET NULL"))
    product_id: Mapped[int] = mapped_column(ForeignKey("products.product_id", ondelete="CASCADE"), nullable=False)
    event_type: Mapped[str] = mapped_column(String(50), nullable=False)
    event_time: Mapped[datetime] = mapped_column(DateTime, nullable=False, server_default=func.now())
    quantity: Mapped[int] = mapped_column(Integer, nullable=False, default=1)
    cart_id: Mapped[str | None] = mapped_column(String(128))
    session_id: Mapped[str | None] = mapped_column(String(128))

    user: Mapped["User | None"] = relationship(back_populates="cart_events")
    product: Mapped["Product"] = relationship(back_populates="cart_events")

    __table_args__ = (
        CheckConstraint("quantity > 0", name="ck_cart_events_quantity_positive"),
        Index("ix_cart_events_user_id", "user_id"),
        Index("ix_cart_events_product_id", "product_id"),
        Index("ix_cart_events_event_type", "event_type"),
        Index("ix_cart_events_event_time", "event_time"),
        Index("ix_cart_events_cart_id", "cart_id"),
        Index("ix_cart_events_created_at", "created_at"),
    )


class Wishlist(TimestampMixin, Base):
    __tablename__ = "wishlists"

    id: Mapped[int] = mapped_column("wishlist_id", Integer, primary_key=True, autoincrement=True)
    user_id: Mapped[int] = mapped_column(ForeignKey("users.user_id", ondelete="CASCADE"), nullable=False)
    product_id: Mapped[int] = mapped_column(ForeignKey("products.product_id", ondelete="CASCADE"), nullable=False)

    user: Mapped["User"] = relationship(back_populates="wishlists")
    product: Mapped["Product"] = relationship(back_populates="wishlists")

    __table_args__ = (
        UniqueConstraint("user_id", "product_id", name="uq_wishlists_user_product"),
        Index("ix_wishlists_user_id", "user_id"),
        Index("ix_wishlists_product_id", "product_id"),
    )


class RatingReview(TimestampMixin, Base):
    __tablename__ = "ratings_reviews"

    id: Mapped[int] = mapped_column("review_id", Integer, primary_key=True, autoincrement=True)
    user_id: Mapped[int] = mapped_column(ForeignKey("users.user_id", ondelete="CASCADE"), nullable=False)
    product_id: Mapped[int] = mapped_column(ForeignKey("products.product_id", ondelete="CASCADE"), nullable=False)
    rating: Mapped[int] = mapped_column(Integer, nullable=False)
    review_title: Mapped[str | None] = mapped_column(String(255))
    review_text: Mapped[str | None] = mapped_column(Text)
    review_date: Mapped[datetime] = mapped_column(DateTime, nullable=False, server_default=func.now())
    is_verified_purchase: Mapped[bool] = mapped_column(Boolean, nullable=False, default=False)

    user: Mapped["User"] = relationship(back_populates="ratings_reviews")
    product: Mapped["Product"] = relationship(back_populates="ratings_reviews")

    __table_args__ = (
        CheckConstraint("rating >= 1 AND rating <= 5", name="ck_ratings_reviews_rating_range"),
        UniqueConstraint("user_id", "product_id", name="uq_ratings_reviews_user_product"),
        Index("ix_ratings_reviews_user_id", "user_id"),
        Index("ix_ratings_reviews_product_id", "product_id"),
        Index("ix_ratings_reviews_rating", "rating"),
        Index("ix_ratings_reviews_review_date", "review_date"),
    )


class Recommendation(TimestampMixin, Base):
    __tablename__ = "recommendations"

    id: Mapped[int] = mapped_column("recommendation_id", Integer, primary_key=True, autoincrement=True)
    user_id: Mapped[int | None] = mapped_column(ForeignKey("users.user_id", ondelete="SET NULL"))
    product_id: Mapped[int] = mapped_column(ForeignKey("products.product_id", ondelete="CASCADE"), nullable=False)
    recommendation_type: Mapped[str] = mapped_column(String(100), nullable=False)
    algorithm: Mapped[str] = mapped_column(String(100), nullable=False)
    score: Mapped[Numeric] = mapped_column(Numeric(8, 6), nullable=False, default=0)
    explanation: Mapped[str | None] = mapped_column(Text)
    context: Mapped[dict | None] = mapped_column(JSON)
    served_at: Mapped[datetime] = mapped_column(DateTime, nullable=False, server_default=func.now())

    user: Mapped["User | None"] = relationship(back_populates="recommendations")
    product: Mapped["Product"] = relationship(back_populates="recommendations")
    feedback: Mapped[list["RecommendationFeedback"]] = relationship(
        back_populates="recommendation",
        cascade="all, delete-orphan",
    )

    __table_args__ = (
        CheckConstraint("score >= 0", name="ck_recommendations_score_non_negative"),
        Index("ix_recommendations_user_id", "user_id"),
        Index("ix_recommendations_product_id", "product_id"),
        Index("ix_recommendations_type", "recommendation_type"),
        Index("ix_recommendations_algorithm", "algorithm"),
        Index("ix_recommendations_served_at", "served_at"),
    )


class RecommendationFeedback(TimestampMixin, Base):
    __tablename__ = "recommendation_feedback"

    id: Mapped[int] = mapped_column("feedback_id", Integer, primary_key=True, autoincrement=True)
    recommendation_id: Mapped[int] = mapped_column(
        ForeignKey("recommendations.recommendation_id", ondelete="CASCADE"),
        nullable=False,
    )
    user_id: Mapped[int | None] = mapped_column(ForeignKey("users.user_id", ondelete="SET NULL"))
    product_id: Mapped[int] = mapped_column(ForeignKey("products.product_id", ondelete="CASCADE"), nullable=False)
    feedback_type: Mapped[str] = mapped_column("action", String(50), nullable=False)
    timestamp: Mapped[datetime] = mapped_column(DateTime, nullable=False, server_default=func.now())
    session_id: Mapped[str | None] = mapped_column(String(128))
    feedback_metadata: Mapped[dict | None] = mapped_column("metadata", JSON)

    recommendation: Mapped["Recommendation"] = relationship(back_populates="feedback")
    user: Mapped["User | None"] = relationship(back_populates="recommendation_feedback")
    product: Mapped["Product"] = relationship(back_populates="recommendation_feedback")

    __table_args__ = (
        CheckConstraint(
            "action IN ('viewed', 'clicked', 'added_to_cart', 'purchased', 'ignored')",
            name="ck_recommendation_feedback_action_allowed",
        ),
        Index("ix_recommendation_feedback_recommendation_id", "recommendation_id"),
        Index("ix_recommendation_feedback_user_id", "user_id"),
        Index("ix_recommendation_feedback_product_id", "product_id"),
        Index("ix_recommendation_feedback_action", "action"),
        Index("ix_recommendation_feedback_timestamp", "timestamp"),
        Index("ix_recommendation_feedback_created_at", "created_at"),
    )
