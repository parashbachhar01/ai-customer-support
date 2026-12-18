from sqlalchemy import Column, Integer, String, Float, Text, ForeignKey
from app.database import Base

class Customer(Base):
    __tablename__ = "customers"
    id = Column(Integer, primary_key=True)
    customer_id = Column(String, unique=True, index=True, nullable=False)
    name = Column(String, nullable=False)
    email = Column(String, nullable=False)

class Order(Base):
    __tablename__ = "orders"
    id = Column(Integer, primary_key=True)
    order_id = Column(String, unique=True, index=True, nullable=False)
    customer_id = Column(String, ForeignKey("customers.customer_id"))
    product = Column(String, nullable=False)
    status = Column(String, nullable=False)
    total = Column(Float, nullable=False)
    tracking_number = Column(String, nullable=True)

class Ticket(Base):
    __tablename__ = "tickets"
    id = Column(Integer, primary_key=True)
    ticket_id = Column(String, unique=True, index=True, nullable=False)
    customer_id = Column(String, nullable=False)
    category = Column(String, nullable=False)
    status = Column(String, default="open")
    summary = Column(Text, nullable=False)

class Message(Base):
    __tablename__ = "messages"
    id = Column(Integer, primary_key=True)
    customer_id = Column(String, nullable=False)
    role = Column(String, nullable=False)
    content = Column(Text, nullable=False)
