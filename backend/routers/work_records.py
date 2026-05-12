from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from datetime import date
from typing import List, Optional

from database import get_db
from new_models import WorkRecord
from schemas import WorkRecordCreate, WorkRecordBatchCreate, WorkRecordResponse
from auth import get_current_user
from models import User, TestItem

router = APIRouter()

@router.post("/batch", response_model=List[WorkRecordResponse])
def create_records(
    data: WorkRecordBatchCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """批量提交工作量记录"""
    if not data.records:
        raise HTTPException(status_code=400, detail="记录不能为空")

    results = []
    record_date = data.record_date or date.today()

    for rec in data.records:
        wr = WorkRecord(
            user_id=current_user.id,
            record_date=record_date,
            record_type=rec.record_type,
            product_id=rec.product_id,
            product_name=rec.product_name,
            item_name=rec.item_name,
            batch_count=rec.batch_count or 0,
            work_hours=rec.work_hours or 0,
            description=rec.description
        )
        db.add(wr)
        db.commit()
        db.refresh(wr)
        results.append(wr)

    return results

@router.get("/my", response_model=List[WorkRecordResponse])
def get_my_records(
    record_date: Optional[date] = None,
    start_date: Optional[date] = None,
    end_date: Optional[date] = None,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    query = db.query(WorkRecord).filter(WorkRecord.user_id == current_user.id)
    if record_date:
        query = query.filter(WorkRecord.record_date == record_date)
    if start_date:
        query = query.filter(WorkRecord.record_date >= start_date)
    if end_date:
        query = query.filter(WorkRecord.record_date <= end_date)
    return query.order_by(WorkRecord.record_date.desc()).all()

@router.get("/my/summary")
def get_my_summary(
    year: int = None,
    month: int = None,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    if not year:
        year = date.today().year
    if not month:
        month = date.today().month

    from calendar import monthrange
    start = date(year, month, 1)
    end = date(year, month, monthrange(year, month)[1])

    records = db.query(WorkRecord).filter(
        WorkRecord.user_id == current_user.id,
        WorkRecord.record_date >= start,
        WorkRecord.record_date <= end
    ).all()

    test = [r for r in records if r.record_type == 'test']
    monitor = [r for r in records if r.record_type == 'monitor']
    other = [r for r in records if r.record_type == 'other']

    return {
        "total_batches": sum(r.batch_count for r in test),
        "test_hours": round(sum(r.work_hours for r in test), 2),
        "monitor_count": len(monitor),
        "monitor_hours": round(sum(r.work_hours for r in monitor), 2),
        "other_count": len(other),
        "other_hours": round(sum(r.work_hours for r in other), 2),
        "total_hours": round(sum(r.work_hours for r in records), 2),
        "work_days": len(set(r.record_date for r in records))
    }
