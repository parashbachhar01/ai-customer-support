import os
from pathlib import Path

from dotenv import load_dotenv
from sqlalchemy import create_engine, event
from sqlalchemy.engine import URL, make_url
from sqlalchemy.orm import declarative_base, sessionmaker

load_dotenv()

APP_ENV = os.getenv("APP_ENV", "development").strip().lower()
if APP_ENV not in {"dev", "development", "test", "staging", "prod", "production"}:
    raise ValueError(
        "APP_ENV must be development (dev), test, staging, or production (prod)"
    )
_DEMO_DATA_DEFAULT = APP_ENV in {"dev", "development", "test"}


def _environment_flag(name: str, default: bool) -> bool:
    value = os.getenv(name)
    if value is None:
        return default

    normalized = value.strip().lower()
    if normalized in {"1", "true", "yes", "on"}:
        return True
    if normalized in {"0", "false", "no", "off"}:
        return False
    raise ValueError(f"{name} must be a boolean value")


SEED_DEMO_DATA = _environment_flag("SEED_DEMO_DATA", _DEMO_DATA_DEFAULT)
DATABASE_URL = os.getenv("DATABASE_URL") or URL.create(
    "sqlite",
    database=str(Path(__file__).resolve().parent.parent / "support.db"),
)

_database_url = make_url(DATABASE_URL)
_connect_args = (
    {"check_same_thread": False}
    if _database_url.get_backend_name() == "sqlite"
    else {}
)
engine = create_engine(
    DATABASE_URL,
    connect_args=_connect_args,
    pool_pre_ping=True,
    pool_recycle=1800,
)

if engine.dialect.name == "sqlite":
    @event.listens_for(engine, "connect")
    def _configure_sqlite_connection(dbapi_connection, connection_record):
        cursor = dbapi_connection.cursor()
        cursor.execute("PRAGMA foreign_keys=ON")
        cursor.execute("PRAGMA busy_timeout=5000")
        cursor.close()


SessionLocal = sessionmaker(
    autocommit=False,
    autoflush=False,
    expire_on_commit=False,
    bind=engine,
)
Base = declarative_base()


def init_db() -> None:
    from app import models

    Base.metadata.create_all(bind=engine)
    if SEED_DEMO_DATA:
        seed_demo_data()


def seed_demo_data() -> None:
    from app.models import Customer, Order

    with SessionLocal.begin() as db:
        if not db.query(Customer).filter_by(customer_id="CUST-1001").first():
            db.add(Customer(
                customer_id="CUST-1001",
                name="Tony Stark",
                email="tonystark@example.com",
            ))
        if not db.query(Order).filter_by(order_id="ORD-5001").first():
            db.add(Order(
                order_id="ORD-5001",
                customer_id="CUST-1001",
                product="Laptop",
                status="Shipped",
                total=899.00,
                tracking_number="TRK-782190",
            ))
        if not db.query(Order).filter_by(order_id="ORD-5002").first():
            db.add(Order(
                order_id="ORD-5002",
                customer_id="CUST-1001",
                product="Wireless Headphones",
                status="Processing",
                total=129.00,
                tracking_number=None,
            ))
