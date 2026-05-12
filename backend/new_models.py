from sqlalchemy import Column, Integer, String, Float, Boolean, DateTime, Date, ForeignKey, Text
from sqlalchemy.orm import relationship
from datetime import datetime
import database

class WorkRecord(database.Base):
    __tablename__ = "work_records"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"), index=True, nullable=False)
    record_date = Column(Date, index=True, nullable=False)
    record_type = Column(String(20), nullable=False)  # 'test' / 'monitor' / 'other'
    product_id = Column(Integer, ForeignKey("products.id"), nullable=True)
    product_name = Column(String(200), nullable=True)
    item_name = Column(String(200), nullable=False)
    batch_count = Column(Integer, default=0)
    work_hours = Column(Float, default=0.0)
    is_manual_hours = Column(Boolean, default=True)  # 保留列兼容旧数据
    description = Column(Text, nullable=True)
    src_id = Column(Integer, nullable=True)
    created_at = Column(DateTime, default=datetime.utcnow)

    user = relationship("User")
    product = relationship("Product", lazy="joined")
