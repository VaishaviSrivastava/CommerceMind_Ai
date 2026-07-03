from database.models import ProductView


class ProductViewService:

    def __init__(self, db):
        self.db = db

    def log_view(
        self,
        user_id,
        product_id,
        session_id,
        source,
    ):

        view = ProductView(
            user_id=user_id,
            product_id=product_id,
            session_id=session_id,
            source=source,
        )

        self.db.add(view)
        self.db.commit()

        return view