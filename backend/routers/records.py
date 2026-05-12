from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from datetime import date
from typing import List, Optional

from database import get_db
from models import User, Product, TestItem
from schemas import (
    ProductResponse, TestItemResponse, RecordCreate, RecordBatchCreate, RecordResponse
)
from auth import get_current_user
import crud

router = APIRouter()

@router.get("/products", response_model=List[ProductResponse])
def get_products(
    category: Optional[str] = None,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    products = crud.get_products(db, category=category)
    return products

@router.get("/products/{product_id}", response_model=ProductResponse)
def get_product(
    product_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    product = crud.get_product(db, product_id)
    if not product:
        raise HTTPException(status_code=404, detail="检品不存在")
    return product

@router.get("/products/{product_id}/items", response_model=List[TestItemResponse])
def get_product_items(
    product_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    items = crud.get_test_items(db, product_id)
    return items

@router.post("/", response_model=List[RecordResponse])
def create_records(
    data: RecordBatchCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    if not data.records:
        raise HTTPException(status_code=400, detail="记录不能为空")
    
    results = []
    for record_data in data.records:
        record = crud.create_record(db, current_user.id, record_data, data.record_date)
        db.commit()
        db.refresh(record)
        
        results.append({
            "id": record.id,
            "user_id": record.user_id,
            "record_date": record.record_date,
            "product_id": record.product_id,
            "product_name": record.product.name,
            "test_item_id": record.test_item_id,
            "test_item_name": record.test_item.item_name,
            "batch_count": record.batch_count,
            "work_hours": record.work_hours
        })
    
    return results

@router.get("/my", response_model=List[RecordResponse])
def get_my_records(
    record_date: Optional[date] = None,
    start_date: Optional[date] = None,
    end_date: Optional[date] = None,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    records = crud.get_user_records(db, current_user.id, record_date, start_date, end_date)
    
    results = []
    for r in records:
        results.append({
            "id": r.id,
            "user_id": r.user_id,
            "record_date": r.record_date,
            "product_id": r.product_id,
            "product_name": r.product.name if r.product else "",
            "test_item_id": r.test_item_id,
            "test_item_name": r.test_item.item_name if r.test_item else "",
            "batch_count": r.batch_count,
            "work_hours": r.work_hours
        })
    return results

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
    
    return crud.get_user_monthly_summary(db, current_user.id, year, month)
