from __future__ import annotations

from sqlalchemy import inspect, text
from sqlalchemy.engine import Engine

from database.database import engine


ORDER_COLUMN_DEFINITIONS: dict[str, str] = {
    "payment_method": "VARCHAR(50) NULL",
    "shipping_full_name": "VARCHAR(255) NULL",
    "shipping_phone": "VARCHAR(32) NULL",
    "shipping_address_line": "VARCHAR(255) NULL",
    "shipping_city": "VARCHAR(120) NULL",
    "shipping_state": "VARCHAR(120) NULL",
    "shipping_postal_code": "VARCHAR(32) NULL",
    "shipping_country": "VARCHAR(120) NULL",
}


def sync_database_schema(db_engine: Engine | None = None) -> None:
    current_engine = db_engine or engine
    inspector = inspect(current_engine)

    if "orders" not in inspector.get_table_names():
        return

    existing_columns = {
        column["name"]
        for column in inspector.get_columns("orders")
    }

    with current_engine.begin() as connection:
        for column_name, column_definition in ORDER_COLUMN_DEFINITIONS.items():
            if column_name in existing_columns:
                continue

            connection.execute(
                text(
                    f"ALTER TABLE orders ADD COLUMN {column_name} {column_definition}"
                )
            )
