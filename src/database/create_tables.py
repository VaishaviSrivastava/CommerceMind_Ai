from pathlib import Path
import sys


PROJECT_ROOT = Path(__file__).resolve().parents[2]
SRC_ROOT = PROJECT_ROOT / "src"
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))
if str(SRC_ROOT) not in sys.path:
    sys.path.insert(0, str(SRC_ROOT))

from database.database import Base, engine
from database import models  # noqa: F401
from database.schema_sync import sync_database_schema


def create_tables() -> None:
    Base.metadata.create_all(bind=engine)
    sync_database_schema(engine)


if __name__ == "__main__":
    create_tables()
    print("CommerceMind AI database tables created.")
