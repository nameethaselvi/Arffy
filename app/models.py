from sqlalchemy import Column, Integer, String, Float, Text, ForeignKey
from sqlalchemy.orm import relationship
from .database import Base

class User(Base):
    __tablename__ = "users"

    id = Column(String, primary_key=True, index=True)
    name = Column(String, nullable=False)
    email = Column(String, unique=True, index=True, nullable=False)
    phone = Column(String, nullable=True)

    # Relationships
    orders = relationship("Order", back_populates="user")

class Product(Base):
    __tablename__ = "products"

    id = Column(String, primary_key=True, index=True)
    name = Column(String, index=True, nullable=False)
    description = Column(Text, nullable=True)
    price = Column(Float, nullable=False)
    stock = Column(Integer, default=0)
    specifications = Column(Text, nullable=True)  # JSON or comma-separated list
    warranty_info = Column(String, nullable=True)
    category = Column(String, index=True, nullable=True)

    # Relationships
    orders = relationship("Order", back_populates="product")

class Order(Base):
    __tablename__ = "orders"

    id = Column(String, primary_key=True, index=True)  # e.g., ORD-2026-9872
    user_id = Column(String, ForeignKey("users.id"), nullable=False)
    product_id = Column(String, ForeignKey("products.id"), nullable=False)
    status = Column(String, default="Processing")  # Processing, Shipped, Delivered, Cancelled
    delivery_date = Column(String, nullable=True)
    shipping_carrier = Column(String, nullable=True)
    tracking_number = Column(String, nullable=True)
    shipping_address = Column(String, nullable=False)
    total_amount = Column(Float, nullable=False)

    # Relationships
    user = relationship("User", back_populates="orders")
    product = relationship("Product", back_populates="orders")
    refund = relationship("Refund", back_populates="order", uselist=False)

class Refund(Base):
    __tablename__ = "refunds"

    id = Column(String, primary_key=True, index=True)  # e.g., REF-2026-8801
    order_id = Column(String, ForeignKey("orders.id"), nullable=False)
    status = Column(String, default="Requested")  # Requested, Approved, Processing, Completed, Rejected
    progress_percent = Column(Integer, default=0)
    reason = Column(String, nullable=False)
    expected_completion_date = Column(String, nullable=True)
    amount_refunded = Column(Float, nullable=False)

    # Relationships
    order = relationship("Order", back_populates="refund")

class FAQ(Base):
    __tablename__ = "faqs"

    id = Column(Integer, primary_key=True, index=True, autoincrement=True)
    question = Column(String, nullable=False)
    answer = Column(Text, nullable=False)
    category = Column(String, index=True, nullable=True)

class Escalation(Base):
    __tablename__ = "escalations"

    id = Column(String, primary_key=True, index=True)  # e.g., ESC-2026-001
    user_name = Column(String, nullable=False)
    user_email = Column(String, nullable=False)
    issue_description = Column(Text, nullable=False)
    status = Column(String, default="Open")  # Open, In Progress, Resolved
    priority = Column(String, default="Medium")  # Low, Medium, High
    created_at = Column(String, nullable=False)  # ISO Date String
