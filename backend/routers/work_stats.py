from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session
from datetime import date
from typing import List, Optional
from calendar import monthrange
import csv
import io

from database import get_db
from new_models import WorkRecord
from auth import get_current_admin
from schemas import WorkStatsItem
from models import User

router = APIRouter()

@router.get("/monthly", response_model=List[WorkStatsItem])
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

    start = date(year, month, 1)
    end = date(year, month, monthrange(year, month)[1])

    users = db.query(User)
    if department:
        users = users.filter(User.department == department)

    results = []
    for u in users.all():
        recs = db.query(WorkRecord).filter(
            WorkRecord.user_id == u.id,
            WorkRecord.record_date >= start,
            WorkRecord.record_date <= end
        ).all()

        test = [r for r in recs if r.record_type == 'test']
        monitor = [r for r in recs if r.record_type == 'monitor']
        other = [r for r in recs if r.record_type == 'other']

        test_batches = sum(r.batch_count for r in test)
        test_hours = sum(r.work_hours for r in test)
        monitor_hours = sum(r.work_hours for r in monitor)
        other_hours = sum(r.work_hours for r in other)
        total_hours = test_hours + monitor_hours + other_hours

        work_days = len(set(r.record_date for r in recs))

        results.append(WorkStatsItem(
            user_id=u.id,
            user_name=u.real_name,
            department=u.department,
            test_batches=test_batches,
            test_hours=round(test_hours, 2),
            test_efficiency=round(test_hours / test_batches, 2) if test_batches > 0 else 0.0,
            monitor_count=len(monitor),
            monitor_hours=round(monitor_hours, 2),
            other_count=len(other),
            other_hours=round(other_hours, 2),
            total_hours=round(total_hours, 2),
            work_days=work_days,
            daily_avg=round(total_hours / work_days, 2) if work_days > 0 else 0.0
        ))

    results.sort(key=lambda x: x.total_hours, reverse=True)

    # 添加排名
    for i, s in enumerate(results):
        s.rank = i + 1

    return results

@router.get("/export")
def export_stats(
    year: int = Query(default=None),
    month: int = Query(default=None),
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_admin)
):
    """导出月度统计 CSV（含效率指标）"""
    if not year:
        year = date.today().year
    if not month:
        month = date.today().month

    # 获取统计
    start = date(year, month, 1)
    end = date(year, month, monthrange(year, month)[1])

    output = io.StringIO()
    writer = csv.writer(output)
    writer.writerow([
        "排名", "姓名", "部门",
        "检验批次", "检验工时(h)", "检验效率(h/批)",
        "监控项数", "监控工时(h)",
        "其它项数", "其它工时(h)",
        "总工时(h)", "工作天数", "日均工时(h/天)"
    ])

    users = db.query(User).all()
    data_rows = []
    for u in users:
        recs = db.query(WorkRecord).filter(
            WorkRecord.user_id == u.id,
            WorkRecord.record_date >= start,
            WorkRecord.record_date <= end
        ).all()

        test = [r for r in recs if r.record_type == 'test']
        monitor = [r for r in recs if r.record_type == 'monitor']
        other = [r for r in recs if r.record_type == 'other']

        test_batches = sum(r.batch_count for r in test)
        test_hours = sum(r.work_hours for r in test)
        total_hours = test_hours + sum(r.work_hours for r in monitor) + sum(r.work_hours for r in other)
        work_days = len(set(r.record_date for r in recs))

        data_rows.append((
            u.real_name, u.department,
            test_batches, round(test_hours, 2),
            round(test_hours / test_batches, 2) if test_batches > 0 else 0,
            len(monitor), round(sum(r.work_hours for r in monitor), 2),
            len(other), round(sum(r.work_hours for r in other), 2),
            round(total_hours, 2), work_days,
            round(total_hours / work_days, 2) if work_days > 0 else 0
        ))

    data_rows.sort(key=lambda x: x[10], reverse=True)
    for rank, row in enumerate(data_rows, 1):
        writer.writerow([rank, *row])

    output.seek(0)

    return {
        "filename": f"工作量效率统计_{year}年{month:02d}月.csv",
        "content": output.getvalue()
    }
