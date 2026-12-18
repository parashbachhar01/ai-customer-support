from sqlalchemy import create_engine
from sqlalchemy.orm import declarative_base, sessionmaker

DATABASE_URL = "sqlite:///./support.db"
engine = create_engine(
    DATABASE_URL, connect_args={"check_same_thread": False}
)
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)
Base = declarative_base()

def init_db():
    from app import models
    Base.metadata.create_all(bind=engine)
    seed_demo_data()

def seed_demo_data():
    from app.models import Customer, Order
    db = SessionLocal()
    try:
        if not db.query(Customer).filter_by(customer_id="CUST-1001").first():
            db.add(Customer(
                customer_id="CUST-1001", name="Alex Morgan",
                email="alex@example.com"
            ))
        if not db.query(Order).filter_by(order_id="ORD-5001").first():
            db.add(Order(
                order_id="ORD-5001", customer_id="CUST-1001",
                product="Laptop", status="Shipped", total=899.00,
                tracking_number="TRK-782190"
            ))
        if not db.query(Order).filter_by(order_id="ORD-5002").first():
            db.add(Order(
                order_id="ORD-5002", customer_id="CUST-1001",
                product="Wireless Headphones", status="Processing",
                total=129.00, tracking_number=None
            ))
        db.commit()
    finally:
        db.close()
