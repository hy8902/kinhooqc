from fastapi import APIRouter, Depends, HTTPException, UploadFile, File
from sqlalchemy.orm import Session
from typing import List
import csv
import io

from database import get_db
from models import User, Product, TestItem
from schemas import UserResponse, ProductResponse, TestItemResponse
import schemas
from auth import get_current_admin, get_password_hash
import crud

router = APIRouter()

# === 用户管理 ===

@router.get("/users", response_model=List[UserResponse])
def list_users(db: Session = Depends(get_db), current_user: User = Depends(get_current_admin)):
    return db.query(User).all()

@router.post("/users", response_model=UserResponse)
def create_user(
    user_data: schemas.UserCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_admin)
):
    existing = db.query(User).filter(User.username == user_data.username).first()
    if existing:
        raise HTTPException(status_code=400, detail="用户名已存在")
    
    user = User(
        username=user_data.username,
        password_hash=get_password_hash(user_data.password),
        real_name=user_data.real_name,
        role=user_data.role,
        department=user_data.department
    )
    db.add(user)
    db.commit()
    db.refresh(user)
    return user

@router.put("/users/{user_id}")
def update_user(
    user_id: int,
    user_data: schemas.UserCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_admin)
):
    user = db.query(User).filter(User.id == user_id).first()
    if not user:
        raise HTTPException(status_code=404, detail="用户不存在")
    
    user.real_name = user_data.real_name
    user.role = user_data.role
    user.department = user_data.department
    
    db.commit()
    return {"message": "更新成功"}

@router.delete("/users/{user_id}")
def delete_user(
    user_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_admin)
):
    user = db.query(User).filter(User.id == user_id).first()
    if not user:
        raise HTTPException(status_code=404, detail="用户不存在")
    if user_id == 1:
        raise HTTPException(status_code=400, detail="不能删除超级管理员")
    # 删除关联记录
    from new_models import WorkRecord
    db.query(WorkRecord).filter(WorkRecord.user_id == user_id).delete()
    db.delete(user)
    db.commit()
    return {"message": f"已删除用户 {user.real_name}"}

# === 检品管理 ===

@router.get("/products", response_model=List[ProductResponse])
def list_products(
    category: str = None,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_admin)
):
    return crud.get_products(db, category=category)

@router.post("/products", response_model=ProductResponse)
def create_product(
    product_data: schemas.ProductCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_admin)
):
    product = Product(code=product_data.code, name=product_data.name, category=product_data.category)
    db.add(product)
    db.commit()
    db.refresh(product)
    return product

@router.put("/products/{product_id}", response_model=ProductResponse)
def update_product(
    product_id: int,
    product_data: schemas.ProductCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_admin)
):
    product = db.query(Product).filter(Product.id == product_id).first()
    if not product:
        raise HTTPException(status_code=404, detail="检品不存在")
    product.code = product_data.code
    product.name = product_data.name
    product.category = product_data.category
    db.commit()
    db.refresh(product)
    return product

@router.delete("/products/{product_id}")
def delete_product(
    product_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_admin)
):
    product = db.query(Product).filter(Product.id == product_id).first()
    if not product:
        raise HTTPException(status_code=404, detail="检品不存在")
    # 同时删除关联的检验项目和记录
    db.query(TestItem).filter(TestItem.product_id == product_id).delete()
    db.delete(product)
    db.commit()
    return {"message": f"已删除 {product.name}"}

@router.post("/products/import")
async def import_products(
    file: UploadFile = File(...),
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_admin)
):
    content = await file.read()
    
    reader = csv.DictReader(io.StringIO(content.decode('utf-8-sig')))
    
    imported = 0
    for row in reader:
        product = db.query(Product).filter(Product.name == row.get("品名")).first()
        if not product:
            product = Product(
                code=row.get("物料代码", ""),
                name=row.get("品名", ""),
                category="原料",
                source="csv"
            )
            db.add(product)
            imported += 1
    
    db.commit()
    return {"message": f"成功导入 {imported} 个检品"}

# === 检验项目管理 ===

@router.post("/products/{product_id}/items", response_model=TestItemResponse)
def create_test_item(
    product_id: int,
    item_data: schemas.TestItemCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_admin)
):
    product = db.query(Product).filter(Product.id == product_id).first()
    if not product:
        raise HTTPException(status_code=404, detail="检品不存在")
    
    item = TestItem(
        product_id=product_id,
        item_name=item_data.item_name,
        method=item_data.method,
        fixed_time=item_data.fixed_time,
        unit_time=item_data.unit_time
    )
    db.add(item)
    db.commit()
    db.refresh(item)
    return item

@router.post("/items/import-excel")
async def import_items_excel(
    file: UploadFile = File(...),
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_admin)
):
    import pandas as pd
    
    content = await file.read()
    df = pd.read_excel(io.BytesIO(content))
    
    imported = 0
    
    for _, row in df.iterrows():
        product_name = row.get("品名", "")
        item_name = row.get("项目", "")
        method = row.get("方法", "")
        fixed_time = int(row.get("固定时间（分钟）", 0) or 0)
        unit_time = int(row.get("单位时间（分钟）", 0) or 0)
        
        if not product_name or not item_name:
            continue
        
        product = db.query(Product).filter(Product.name == product_name).first()
        if not product:
            product = Product(name=product_name, source="excel")
            db.add(product)
            db.flush()
        
        item = db.query(TestItem).filter(
            TestItem.product_id == product.id,
            TestItem.item_name == item_name
        ).first()
        
        if not item:
            item = TestItem(
                product_id=product.id,
                item_name=item_name,
                method=method,
                fixed_time=fixed_time,
                unit_time=unit_time
            )
            db.add(item)
            imported += 1
    
    db.commit()
    return {"message": f"成功导入 {imported} 个检验项目"}
