from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from datetime import date
from typing import List, Optional

from database import get_db
from models import User, WorkType
from schemas import WorkTypeResponse, OtherWorkCreate, OtherWorkResponse
from auth import get_current_user
import crud

router = APIRouter()

@router.get("/work-types", response_model=List[WorkTypeResponse])
def get_work_types(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    return crud.get_work_types(db)

@router.post("/", response_model=OtherWorkResponse)
def create_other_work(
    data: OtherWorkCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    work = crud.create_other_work(db, current_user.id, data)
    db.commit()
    db.refresh(work)
    
    return {
        "id": work.id,
        "user_id": work.user_id,
        "work_date": work.work_date,
        "work_type_name": work.work_type.name if work.work_type else data.work_type_name or "自定义",
        "description": work.description,
        "hours": work.hours
    }

@router.get("/my", response_model=List[OtherWorkResponse])
def get_my_other_work(
    start_date: Optional[date] = None,
    end_date: Optional[date] = None,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    records = crud.get_user_other_work(db, current_user.id, start_date, end_date)
    
    results = []
    for r in records:
        results.append({
            "id": r.id,
            "user_id": r.user_id,
            "work_date": r.work_date,
            "work_type_name": r.work_type.name if r.work_type else "自定义",
            "description": r.description,
            "hours": r.hours
        })
    return results
