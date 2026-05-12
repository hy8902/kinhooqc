from sqlalchemy import Column, Integer, String, Float, Boolean, DateTime, Date, ForeignKey, Text
from sqlalchemy.orm import relationship
from datetime import datetime
import database

class User(database.Base):
    __tablename__ = "users"

    id = Column(Integer, primary_key=True, index=True)
    username = Column(String(50), unique=True, index=True, nullable=False)
    password_hash = Column(String(255), nullable=False)
    real_name = Column(String(50), nullable=False)
    role = Column(String(20), default="inspector")
    department = Column(String(50), default="QC")
    created_at = Column(DateTime, default=datetime.utcnow)

    records = relationship("DailyRecord", back_populates="user")
    other_works = relationship("OtherWork", back_populates="user")

class Product(database.Base):
    __tablename__ = "products"

    id = Column(Integer, primary_key=True, index=True)
    code = Column(String(20), index=True)
    name = Column(String(200), nullable=False)
    category = Column(String(50), index=True)
    source = Column(String(20), default="doc")
    created_at = Column(DateTime, default=datetime.utcnow)

    test_items = relationship("TestItem", back_populates="product")

class TestItem(database.Base):
    __tablename__ = "test_items"

    id = Column(Integer, primary_key=True, index=True)
    product_id = Column(Integer, ForeignKey("products.id"), index=True)
    item_name = Column(String(100), nullable=False)
    method = Column(String(100))
    fixed_time = Column(Integer, default=0)
    unit_time = Column(Integer, default=0)
    created_at = Column(DateTime, default=datetime.utcnow)

    product = relationship("Product", back_populates="test_items")
    records = relationship("DailyRecord", back_populates="test_item")

class DailyRecord(database.Base):
    __tablename__ = "daily_records"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"), index=True)
    record_date = Column(Date, index=True)
    product_id = Column(Integer, ForeignKey("products.id"), index=True)
    test_item_id = Column(Integer, ForeignKey("test_items.id"), index=True)
    batch_count = Column(Integer, default=1)
    work_hours = Column(Float, default=0)
    created_at = Column(DateTime, default=datetime.utcnow)

    user = relationship("User", back_populates="records")
    product = relationship("Product")
    test_item = relationship("TestItem", back_populates="records")

class WorkType(database.Base):
    __tablename__ = "work_types"

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String(100), nullable=False)
    is_preset = Column(Boolean, default=True)
    default_hours = Column(Float, default=0)
    created_at = Column(DateTime, default=datetime.utcnow)

    other_works = relationship("OtherWork", back_populates="work_type")

class OtherWork(database.Base):
    __tablename__ = "other_work"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"), index=True)
    work_date = Column(Date, index=True)
    work_type_id = Column(Integer, ForeignKey("work_types.id"))
    description = Column(Text)
    hours = Column(Float, default=0)
    created_at = Column(DateTime, default=datetime.utcnow)

    user = relationship("User", back_populates="other_works")
    work_type = relationship("WorkType", back_populates="other_works")
