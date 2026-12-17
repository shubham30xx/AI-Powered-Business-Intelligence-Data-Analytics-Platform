import datetime
from sqlalchemy import Column, Integer, String, Float, DateTime, ForeignKey, Index
from .connection import Base, engine

class User(Base):
    __tablename__ = "users"
    id = Column(Integer, primary_key=True)
    username = Column(String(80), unique=True, nullable=False)
    password_hash = Column(String(200), nullable=False)

class Dataset(Base):
    __tablename__ = "datasets"
    id = Column(Integer, primary_key=True)
    user_id = Column(Integer, ForeignKey("users.id"), index=True)
    name = Column(String(200)); file_hash = Column(String(64), index=True)
    total = Column(Integer); loaded = Column(Integer); rejected = Column(Integer)
    status = Column(String(20)); uploaded_at = Column(DateTime, default=datetime.datetime.utcnow)

class Customer(Base):
    __tablename__ = "customers"
    id = Column(Integer, primary_key=True)
    dataset_id = Column(Integer, ForeignKey("datasets.id"), index=True)
    customer_id = Column(String(50)); customer_name = Column(String(100))
    segment = Column(String(50)); region = Column(String(50))

class Product(Base):
    __tablename__ = "products"
    id = Column(Integer, primary_key=True)
    dataset_id = Column(Integer, ForeignKey("datasets.id"), index=True)
    product_id = Column(String(80)); product_name = Column(String(255))
    category = Column(String(100)); sub_category = Column(String(100))

class Order(Base):  # one row per order line (an order can hold many products)
    __tablename__ = "orders"
    id = Column(Integer, primary_key=True)
    dataset_id = Column(Integer, ForeignKey("datasets.id"))
    order_id = Column(String(50)); order_date = Column(DateTime); ship_date = Column(DateTime)
    customer_pk = Column(Integer, ForeignKey("customers.id"), index=True)
    product_pk = Column(Integer, ForeignKey("products.id"), index=True)
    sales = Column(Float); profit = Column(Float); quantity = Column(Integer); discount = Column(Float)
    __table_args__ = (Index("ix_orders_ds_date", "dataset_id", "order_date"),)

Base.metadata.create_all(engine)
