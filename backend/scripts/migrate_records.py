"""从旧表 daily_records / other_work 迁移数据到 work_records 统一表"""
import sys
import os
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from database import SessionLocal, engine, Base
from new_models import WorkRecord
from models import DailyRecord, OtherWork

def migrate():
    Base.metadata.create_all(bind=engine)
    db = SessionLocal()

    try:
        # 迁移检验记录
        test_records = db.query(DailyRecord).all()
        migrated = 0
        for r in test_records:
            exists = db.query(WorkRecord).filter(
                WorkRecord.src_id == r.id,
                WorkRecord.record_type == 'test'
            ).first()
            if exists:
                continue
            wr = WorkRecord(
                user_id=r.user_id,
                record_date=r.record_date,
                record_type='test',
                product_id=r.product_id,
                product_name=r.product.name if r.product else None,
                item_name=r.test_item.item_name if r.test_item else '',
                batch_count=r.batch_count or 0,
                work_hours=r.work_hours or 0,
                is_manual_hours=False,
                src_id=r.id
            )
            db.add(wr)
            migrated += 1
        db.commit()
        print(f"已迁移 {migrated} 条检验记录")

        # 迁移其它工作记录
        other_records = db.query(OtherWork).all()
        migrated = 0
        for r in other_records:
            exists = db.query(WorkRecord).filter(
                WorkRecord.src_id == r.id,
                WorkRecord.record_type == 'other'
            ).first()
            if exists:
                continue
            wt_name = r.work_type.name if r.work_type else '其它'
            wr = WorkRecord(
                user_id=r.user_id,
                record_date=r.work_date,
                record_type='other',
                product_name=wt_name,
                item_name=wt_name,
                work_hours=r.hours or 0,
                is_manual_hours=True,
                description=r.description,
                src_id=r.id
            )
            db.add(wr)
            migrated += 1
        db.commit()
        print(f"已迁移 {migrated} 条其它工作记录")

        total = db.query(WorkRecord).count()
        print(f"work_records 表现有记录: {total} 条")

    finally:
        db.close()

if __name__ == "__main__":
    migrate()
