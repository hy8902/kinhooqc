from sqlalchemy.orm import Session
from sqlalchemy import func
from datetime import date, datetime
from typing import List, Optional
import math

from models import User, Product, TestItem, DailyRecord, OtherWork, WorkType
from schemas import RecordCreate, OtherWorkCreate

# === 检品操作 ===

def get_products(db: Session, category: Optional[str] = None, skip: int = 0, limit: int = 2000):
    query = db.query(Product)
    if category:
        query = query.filter(Product.category == category)
    return query.offset(skip).limit(limit).all()

def get_product(db: Session, product_id: int):
    return db.query(Product).filter(Product.id == product_id).first()

# === 检验项目操作 ===

def get_test_items(db: Session, product_id: int):
    return db.query(TestItem).filter(TestItem.product_id == product_id).all()

def get_test_item(db: Session, item_id: int):
    return db.query(TestItem).filter(TestItem.id == item_id).first()

# === 批次记录操作 ===

def create_record(db: Session, user_id: int, record_data: RecordCreate, record_date: date = None):
    test_item = get_test_item(db, record_data.test_item_id)
    if not test_item:
        raise ValueError("检验项目不存在")
    
    total_minutes = test_item.fixed_time + record_data.batch_count * test_item.unit_time
    work_hours = total_minutes / 60.0
    
    record = DailyRecord(
        user_id=user_id,
        record_date=record_date or date.today(),
        product_id=record_data.product_id,
        test_item_id=record_data.test_item_id,
        batch_count=record_data.batch_count,
        work_hours=work_hours
    )
    db.add(record)
    return record

def get_user_records(db: Session, user_id: int, record_date: date = None, 
                     start_date: date = None, end_date: date = None):
    query = db.query(DailyRecord).filter(DailyRecord.user_id == user_id)
    
    if record_date:
        query = query.filter(DailyRecord.record_date == record_date)
    if start_date:
        query = query.filter(DailyRecord.record_date >= start_date)
    if end_date:
        query = query.filter(DailyRecord.record_date <= end_date)
    
    return query.order_by(DailyRecord.record_date.desc()).all()

def get_user_monthly_summary(db: Session, user_id: int, year: int, month: int):
    from calendar import monthrange
    
    start_date = date(year, month, 1)
    end_date = date(year, month, monthrange(year, month)[1])
    
    records = get_user_records(db, user_id, start_date=start_date, end_date=end_date)
    
    total_batches = sum(r.batch_count for r in records)
    test_hours = sum(r.work_hours for r in records)
    
    other_records = db.query(OtherWork).filter(
        OtherWork.user_id == user_id,
        OtherWork.work_date >= start_date,
        OtherWork.work_date <= end_date
    ).all()
    other_hours = sum(r.hours for r in other_records)
    
    return {
        "user_id": user_id,
        "year": year,
        "month": month,
        "total_batches": total_batches,
        "test_hours": round(test_hours, 2),
        "other_hours": round(other_hours, 2),
        "total_hours": round(test_hours + other_hours, 2)
    }

# === 工作类型操作 ===

def get_work_types(db: Session):
    return db.query(WorkType).all()

# === 其它工作操作 ===

def create_other_work(db: Session, user_id: int, work_data: OtherWorkCreate):
    work_type_id = work_data.work_type_id
    if work_data.work_type_name and not work_type_id:
        existing = db.query(WorkType).filter(
            WorkType.name == work_data.work_type_name,
            WorkType.is_preset == False
        ).first()
        if existing:
            work_type_id = existing.id
        else:
            work_type = WorkType(
                name=work_data.work_type_name,
                is_preset=False
            )
            db.add(work_type)
            db.commit()
            db.refresh(work_type)
            work_type_id = work_type.id
    
    work = OtherWork(
        user_id=user_id,
        work_date=work_data.work_date or date.today(),
        work_type_id=work_type_id,
        description=work_data.description,
        hours=work_data.hours
    )
    db.add(work)
    return work

def get_user_other_work(db: Session, user_id: int, start_date: date = None, end_date: date = None):
    query = db.query(OtherWork).filter(OtherWork.user_id == user_id)
    if start_date:
        query = query.filter(OtherWork.work_date >= start_date)
    if end_date:
        query = query.filter(OtherWork.work_date <= end_date)
    return query.order_by(OtherWork.work_date.desc()).all()

# === 统计操作 ===

def get_monthly_stats(db: Session, year: int, month: int, department: str = None):
    from calendar import monthrange
    
    start_date = date(year, month, 1)
    end_date = date(year, month, monthrange(year, month)[1])
    
    query = db.query(User)
    if department:
        query = query.filter(User.department == department)
    users = query.all()
    
    stats = []
    for user in users:
        summary = get_user_monthly_summary(db, user.id, year, month)
        stats.append({
            "user_id": user.id,
            "user_name": user.real_name,
            "department": user.department,
            **summary
        })
    
    stats.sort(key=lambda x: x["total_hours"], reverse=True)
    
    for i, s in enumerate(stats):
        s["rank"] = i + 1
    
    return stats

def get_trend_data(db: Session, months: int = 6):
    from calendar import monthrange
    
    result = []
    today = date.today()
    
    for i in range(months):
        year = today.year
        month = today.month - i
        while month <= 0:
            month += 12
            year -= 1
        
        summary_list = get_monthly_stats(db, year, month)
        total_hours = sum(s["total_hours"] for s in summary_list)
        user_count = len([s for s in summary_list if s["total_hours"] > 0])
        
        result.append({
            "year": year,
            "month": month,
            "label": f"{year}-{month:02d}",
            "total_hours": round(total_hours, 2),
            "user_count": user_count
        })
    
    return list(reversed(result))
