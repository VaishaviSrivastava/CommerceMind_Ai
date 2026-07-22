from sqlalchemy.orm import Session

from database.models import Order, OrderItem


class TransactionLoader:

    @staticmethod
    def load(db: Session):

        completed_orders = (
            db.query(Order)
            .filter(Order.status == "delivered")
            .all()
        )

        transactions = []

        for order in completed_orders:

            items = (
                db.query(OrderItem.product_id)
                .filter(
                    OrderItem.order_id == order.id
                )
                .all()
            )

            transactions.append(
                [
                    item[0]
                    for item in items
                ]
            )

        return transactions