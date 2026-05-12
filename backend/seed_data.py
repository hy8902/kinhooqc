from sqlalchemy.orm import Session
from models import User, Product, TestItem, WorkType
from auth import get_password_hash

def seed_data(db: Session):
    admin = db.query(User).filter(User.username == "admin").first()
    if not admin:
        admin = User(
            username="admin",
            password_hash=get_password_hash("admin123"),
            real_name="管理员",
            role="admin",
            department="QC"
        )
        db.add(admin)
    
    test_user = db.query(User).filter(User.username == "test").first()
    if not test_user:
        test_user = User(
            username="test",
            password_hash=get_password_hash("test123"),
            real_name="测试用户",
            role="inspector",
            department="QC"
        )
        db.add(test_user)
    
    preset_types = [
        ("方法开发", True, 4.0),
        ("仪器维护", True, 2.0),
        ("培训", True, 3.0),
        ("会议", True, 1.0),
        ("文件整理", True, 2.0),
        ("标准品标定", True, 3.0),
    ]
    
    for name, is_preset, default_hours in preset_types:
        existing = db.query(WorkType).filter(WorkType.name == name).first()
        if not existing:
            wt = WorkType(name=name, is_preset=is_preset, default_hours=default_hours)
            db.add(wt)
    
    db.commit()
    print("数据初始化完成")
