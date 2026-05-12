from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session
from datetime import date
from typing import Optional, List
import io
import csv

from database import get_db
from models import User
from schemas import MonthlyStats
from auth import get_current_admin
import crud

router = APIRouter()

@router.get("/monthly", response_model=List[MonthlyStats])
def get_monthly_stats(
    year: int = Query(default=None),
    month: int = Query(default=None),
    department: Optional[str] = None,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_admin)
):
    if not year:
        year = date.today().year
    if not month:
        month = date.today().month
    
    return crud.get_monthly_stats(db, year, month, department)

@router.get("/trend")
def get_trend(
    months: int = Query(default=6, ge=1, le=24),
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_admin)
):
    return crud.get_trend_data(db, months)

@router.get("/export")
def export_stats(
    year: int = Query(default=None),
    month: int = Query(default=None),
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_admin)
):
    if not year:
        year = date.today().year
    if not month:
        month = date.today().month
    
    stats = crud.get_monthly_stats(db, year, month)
    
    output = io.StringIO()
    writer = csv.writer(output)
    writer.writerow(["排名", "姓名", "部门", "检验批次", "检验工时(h)", "其它工时(h)", "总工时(h)"])
    
    for s in stats:
        writer.writerow([
            s["rank"],
            s["user_name"],
            s.get("department", ""),
            s["total_batches"],
            s["test_hours"],
            s["other_hours"],
            s["total_hours"]
        ])
    
    output.seek(0)
    
    return {
        "filename": f"工时统计_{year}年{month:02d}月.csv",
        "content": output.getvalue()
    }
