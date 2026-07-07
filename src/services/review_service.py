from __future__ import annotations

from datetime import datetime
from decimal import Decimal, ROUND_HALF_UP

from sqlalchemy import func
from sqlalchemy.orm import Session

from database.models import Product, RatingReview, User
from services.order_service import OrderService
from services.shopping_service import ShoppingActionError


class ReviewService:
    def __init__(self, db: Session) -> None:
        self.db = db

    def get_product_reviews(self, *, product_id: int) -> list[dict[str, object]]:
        self._require_product(product_id)

        reviews = (
            self.db.query(RatingReview, User)
            .join(User, RatingReview.user_id == User.id)
            .filter(RatingReview.product_id == product_id)
            .order_by(RatingReview.review_date.desc(), RatingReview.created_at.desc())
            .all()
        )

        return [
            self._serialize_review(review, user)
            for review, user in reviews
        ]

    def submit_review(
        self,
        *,
        user_id: int,
        product_id: int,
        rating: int,
        review_title: str | None = None,
        review_text: str | None = None,
    ) -> tuple[dict[str, object], bool]:
        user = self._require_user(user_id)
        product = self._require_product(product_id)

        if rating < 1 or rating > 5:
            raise ShoppingActionError("Rating must be between 1 and 5.")

        review_title = (review_title or "").strip() or None
        review_text = (review_text or "").strip() or None
        is_verified_purchase = OrderService(self.db).has_purchased_product(
            user_id=user_id,
            product_id=product_id,
        )

        existing_review = (
            self.db.query(RatingReview)
            .filter(
                RatingReview.user_id == user_id,
                RatingReview.product_id == product_id,
            )
            .first()
        )

        created = existing_review is None
        review = existing_review or RatingReview(
            user_id=user_id,
            product_id=product_id,
            rating=rating,
            review_title=review_title,
            review_text=review_text,
            is_verified_purchase=is_verified_purchase,
        )

        review.rating = rating
        review.review_title = review_title
        review.review_text = review_text
        review.is_verified_purchase = is_verified_purchase
        review.review_date = datetime.utcnow()

        if created:
            self.db.add(review)

        self.db.flush()
        self._update_product_rating_summary(product)
        self.db.commit()
        self.db.refresh(review)
        self.db.refresh(product)

        return self._serialize_review(review, user), created

    def _update_product_rating_summary(self, product: Product) -> None:
        average_rating, review_count = (
            self.db.query(
                func.avg(RatingReview.rating),
                func.count(RatingReview.id),
            )
            .filter(RatingReview.product_id == product.id)
            .one()
        )

        if average_rating is None:
            product.rating = None
            product.review_count = 0
            return

        product.rating = Decimal(str(average_rating)).quantize(
            Decimal("0.1"),
            rounding=ROUND_HALF_UP,
        )
        product.review_count = int(review_count or 0)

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

    def _serialize_review(self, review: RatingReview, user: User) -> dict[str, object]:
        return {
            "review_id": review.id,
            "user_id": review.user_id,
            "reviewer_name": user.full_name or user.email,
            "rating": review.rating,
            "review_title": review.review_title,
            "review_text": review.review_text,
            "review_date": review.review_date.isoformat() if review.review_date else None,
            "is_verified_purchase": review.is_verified_purchase,
        }
