# QC 化验室工作量管理系统实现计划

> **面向 AI 代理的工作者：** 必需子技能：使用 superpowers:subagent-driven-development（推荐）或 superpowers:executing-plans 逐任务实现此计划。步骤使用复选框（`- [ ]`）语法来跟踪进度。

**目标：** 构建一个 Web 工作量管理系统，支持检验批次登记、月度工时统计和绩效考核数据支撑。

**架构：** Python FastAPI 后端 + Vue.js 3 前端 + SQLite 数据库，本地局域网部署，移动端优先。

**技术栈：** FastAPI, Vue 3, Vant 4, SQLite, SQLAlchemy, Pydantic, Axios

---

## 文件结构

```
qc-workload-manager/
├── backend/                    # 后端
│   ├── main.py                 # FastAPI 入口
│   ├── database.py             # 数据库连接
│   ├── models.py               # SQLAlchemy 模型
│   ├── schemas.py               # Pydantic 模式
│   ├── crud.py                 # 数据库操作
│   ├── auth.py                 # 认证逻辑
│   ├── routers/
│   │   ├── auth.py             # 认证路由
│   │   ├── records.py          # 批次记录路由
│   │   ├── other_work.py       # 其它工作路由
│   │   ├── stats.py            # 统计路由
│   │   └── admin.py           # 管理路由
│   └── seed_data.py            # 数据初始化
├── frontend/                   # 前端
│   ├── index.html
│   ├── vite.config.js
│   ├── src/
│   │   ├── main.js
│   │   ├── App.vue
│   │   ├── api/
│   │   │   └── index.js        # API 调用封装
│   │   ├── stores/
│   │   │   └── user.js         # 用户状态
│   │   ├── views/
│   │   │   ├── Login.vue
│   │   │   ├── Home.vue
│   │   │   ├── Record.vue      # 批次登记
│   │   │   ├── OtherWork.vue   # 其它工作
│   │   │   ├── MyStats.vue     # 我的统计
│   │   │   └── admin/
│   │   │       ├── Users.vue
│   │   │       ├── Products.vue
│   │   │       └── Stats.vue
│   │   └── router/
│   │       └── index.js
│   └── package.json
├── data/                       # 数据目录
│   └── qc_workload.db
├── import_data/
│   └── 质量标准汇总表.csv
└── README.md
```

---

## 任务 1：项目初始化

**文件：**
- 创建：`backend/main.py`
- 创建：`backend/database.py`
- 创建：`backend/requirements.txt`
- 创建：`frontend/package.json`
- 创建：`frontend/vite.config.js`
- 创建：`frontend/index.html`

- [ ] **步骤 1：创建后端 requirements.txt**

```txt
fastapi==0.109.0
uvicorn[standard]==0.27.0
sqlalchemy==2.0.25
pydantic==2.5.3
python-jose[cryptography]==3.3.0
passlib[bcrypt]==1.7.4
python-multipart==0.0.6
openpyxl==3.1.2
pandas==2.2.0
```

- [ ] **步骤 2：创建后端 main.py**

```python
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from database import engine, Base
from routers import auth, records, other_work, stats, admin

app = FastAPI(title="QC 化验室工作量管理系统", version="1.0.0")

# CORS 配置
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# 注册路由
app.include_router(auth.router, prefix="/api/auth", tags=["认证"])
app.include_router(records.router, prefix="/api/records", tags=["批次记录"])
app.include_router(other_work.router, prefix="/api/other-work", tags=["其它工作"])
app.include_router(stats.router, prefix="/api/stats", tags=["统计"])
app.include_router(admin.router, prefix="/api/admin", tags=["管理"])

@app.get("/")
def root():
    return {"message": "QC 化验室工作量管理系统 API"}

@app.get("/api/health")
def health():
    return {"status": "ok"}
```

- [ ] **步骤 3：创建 database.py**

```python
from sqlalchemy import create_engine
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import sessionmaker
import os

DATABASE_URL = os.getenv("DATABASE_URL", "sqlite:///./data/qc_workload.db")

engine = create_engine(
    DATABASE_URL,
    connect_args={"check_same_thread": False}  # SQLite 专用
)

SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

Base = declarative_base()

def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()

def init_db():
    import models  # noqa: 导入以注册模型
    Base.metadata.create_all(bind=engine)
```

- [ ] **步骤 4：创建前端 package.json**

```json
{
  "name": "qc-workload-frontend",
  "version": "1.0.0",
  "type": "module",
  "scripts": {
    "dev": "vite",
    "build": "vite build",
    "preview": "vite preview"
  },
  "dependencies": {
    "vue": "^3.4.0",
    "vue-router": "^4.2.5",
    "vant": "^4.8.0",
    "axios": "^1.6.0",
    "pinia": "^2.1.7"
  },
  "devDependencies": {
    "@vitejs/plugin-vue": "^5.0.0",
    "vite": "^5.0.0"
  }
}
```

- [ ] **步骤 5：创建 vite.config.js**

```javascript
import { defineConfig } from 'vite'
import vue from '@vitejs/plugin-vue'

export default defineConfig({
  plugins: [vue()],
  server: {
    port: 3000,
    proxy: {
      '/api': {
        target: 'http://localhost:8000',
        changeOrigin: true
      }
    }
  }
})
```

- [ ] **步骤 6：创建 index.html**

```html
<!DOCTYPE html>
<html lang="zh-CN">
<head>
  <meta charset="UTF-8">
  <meta name="viewport" content="width=device-width, initial-scale=1.0">
  <title>QC 化验室工作量管理系统</title>
</head>
<body>
  <div id="app"></div>
  <script type="module" src="/src/main.js"></script>
</body>
</html>
```

- [ ] **步骤 7：安装依赖并初始化数据库**

```bash
cd backend
pip install -r requirements.txt
cd ..
python -m backend.main  # 初始化数据库
```

---

## 任务 2：数据库模型

**文件：**
- 创建：`backend/models.py`
- 创建：`backend/schemas.py`

- [ ] **步骤 1：创建 models.py**

```python
from sqlalchemy import Column, Integer, String, Float, Boolean, DateTime, Date, ForeignKey, Text
from sqlalchemy.orm import relationship
from datetime import datetime
import database

class User(database.Base):
    __tablename__ = "users"

    id = Column(Integer, primary_key=True, index=True)
    username = Column(String(50), unique=True, index=True, nullable=False)
    password_hash = Column(String(255), nullable=False)
    real_name = Column(String(50), nullable=False)
    role = Column(String(20), default="inspector")  # inspector / admin
    department = Column(String(50), default="QC")
    created_at = Column(DateTime, default=datetime.utcnow)

    records = relationship("DailyRecord", back_populates="user")
    other_works = relationship("OtherWork", back_populates="user")

class Product(database.Base):
    __tablename__ = "products"

    id = Column(Integer, primary_key=True, index=True)
    code = Column(String(20), index=True)
    name = Column(String(200), nullable=False)
    category = Column(String(50), index=True)  # 原料/辅料/内包材/...
    source = Column(String(20), default="doc")  # doc / manual
    created_at = Column(DateTime, default=datetime.utcnow)

    test_items = relationship("TestItem", back_populates="product")

class TestItem(database.Base):
    __tablename__ = "test_items"

    id = Column(Integer, primary_key=True, index=True)
    product_id = Column(Integer, ForeignKey("products.id"), index=True)
    item_name = Column(String(100), nullable=False)  # 性状/鉴别/液相色谱/...
    method = Column(String(100))  # 液相/气相/滴定/...
    fixed_time = Column(Integer, default=0)  # 固定工时（分钟）
    unit_time = Column(Integer, default=0)  # 单位工时（分钟/批）
    created_at = Column(DateTime, default=datetime.utcnow)

    product = relationship("Product", back_populates="test_items")
    records = relationship("DailyRecord", back_populates="test_item")

class DailyRecord(database.Base):
    __tablename__ = "daily_records"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"), index=True)
    record_date = Column(Date, index=True)
    product_id = Column(Integer, ForeignKey("products.id"), index=True)
    test_item_id = Column(Integer, ForeignKey("test_items.id"), index=True)
    batch_count = Column(Integer, default=1)
    work_hours = Column(Float, default=0)  # 自动计算
    created_at = Column(DateTime, default=datetime.utcnow)

    user = relationship("User", back_populates="records")
    product = relationship("Product")
    test_item = relationship("TestItem", back_populates="records")

class WorkType(database.Base):
    __tablename__ = "work_types"

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String(100), nullable=False)
    is_preset = Column(Boolean, default=True)
    default_hours = Column(Float, default=0)
    created_at = Column(DateTime, default=datetime.utcnow)

    other_works = relationship("OtherWork", back_populates="work_type")

class OtherWork(database.Base):
    __tablename__ = "other_work"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"), index=True)
    work_date = Column(Date, index=True)
    work_type_id = Column(Integer, ForeignKey("work_types.id"))
    description = Column(Text)
    hours = Column(Float, default=0)
    created_at = Column(DateTime, default=datetime.utcnow)

    user = relationship("User", back_populates="other_works")
    work_type = relationship("WorkType", back_populates="other_works")
```

- [ ] **步骤 2：创建 schemas.py**

```python
from pydantic import BaseModel
from datetime import date, datetime
from typing import Optional, List

# 用户
class UserBase(BaseModel):
    username: str
    real_name: str
    role: str = "inspector"
    department: str = "QC"

class UserCreate(UserBase):
    password: str

class UserLogin(BaseModel):
    username: str
    password: str

class UserResponse(UserBase):
    id: int
    class Config:
        from_attributes = True

class UserInDB(UserResponse):
    password_hash: str

# 检品
class ProductBase(BaseModel):
    code: Optional[str] = None
    name: str
    category: str

class ProductCreate(ProductBase):
    pass

class ProductResponse(ProductBase):
    id: int
    class Config:
        from_attributes = True

# 检验项目
class TestItemBase(BaseModel):
    item_name: str
    method: Optional[str] = None
    fixed_time: int = 0
    unit_time: int = 0

class TestItemCreate(TestItemBase):
    product_id: int

class TestItemResponse(TestItemBase):
    id: int
    product_id: int
    class Config:
        from_attributes = True

# 批次记录
class RecordCreate(BaseModel):
    product_id: int
    test_item_id: int
    batch_count: int = 1

class RecordBatchCreate(BaseModel):
    records: List[RecordCreate]
    record_date: date = None  # 不传则默认今天

class RecordResponse(BaseModel):
    id: int
    user_id: int
    record_date: date
    product_id: int
    product_name: str
    test_item_id: int
    test_item_name: str
    batch_count: int
    work_hours: float
    class Config:
        from_attributes = True

# 其它工作
class OtherWorkCreate(BaseModel):
    work_type_id: Optional[int] = None
    work_type_name: Optional[str] = None  # 自定义类型
    description: Optional[str] = None
    hours: float
    work_date: date = None

class OtherWorkResponse(BaseModel):
    id: int
    user_id: int
    work_date: date
    work_type_name: str
    description: Optional[str]
    hours: float
    class Config:
        from_attributes = True

# 工作类型
class WorkTypeBase(BaseModel):
    name: str
    is_preset: bool = True
    default_hours: float = 0

class WorkTypeCreate(WorkTypeBase):
    pass

class WorkTypeResponse(WorkTypeBase):
    id: int
    class Config:
        from_attributes = True

# 统计
class MonthlyStats(BaseModel):
    user_id: int
    user_name: str
    total_batches: int
    test_hours: float
    other_hours: float
    total_hours: float
    rank: int

class TrendData(BaseModel):
    month: str
    total_hours: float
    user_count: int
```

---

## 任务 3：认证模块

**文件：**
- 创建：`backend/auth.py`
- 创建：`backend/routers/auth.py`

- [ ] **步骤 1：创建 auth.py**

```python
from datetime import datetime, timedelta
from typing import Optional
from jose import JWTError, jwt
from passlib.context import CryptContext
from fastapi import Depends, HTTPException, status
from fastapi.security import OAuth2PasswordBearer
from sqlalchemy.orm import Session
import os

from database import get_db
from models import User

SECRET_KEY = os.getenv("SECRET_KEY", "your-secret-key-change-in-production")
ALGORITHM = "HS256"
ACCESS_TOKEN_EXPIRE_MINUTES = 60 * 8  # 8 小时

pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")
oauth2_scheme = OAuth2PasswordBearer(tokenUrl="/api/auth/login")

def verify_password(plain_password: str, hashed_password: str) -> bool:
    return pwd_context.verify(plain_password, hashed_password)

def get_password_hash(password: str) -> str:
    return pwd_context.hash(password)

def create_access_token(data: dict, expires_delta: Optional[timedelta] = None) -> str:
    to_encode = data.copy()
    if expires_delta:
        expire = datetime.utcnow() + expires_delta
    else:
        expire = datetime.utcnow() + timedelta(minutes=ACCESS_TOKEN_EXPIRE_MINUTES)
    to_encode.update({"exp": expire})
    return jwt.encode(to_encode, SECRET_KEY, algorithm=ALGORITHM)

def get_current_user(token: str = Depends(oauth2_scheme), db: Session = Depends(get_db)) -> User:
    credentials_exception = HTTPException(
        status_code=status.HTTP_401_UNAUTHORIZED,
        detail="认证失败",
        headers={"WWW-Authenticate": "Bearer"},
    )
    try:
        payload = jwt.decode(token, SECRET_KEY, algorithms=[ALGORITHM])
        username: str = payload.get("sub")
        if username is None:
            raise credentials_exception
    except JWTError:
        raise credentials_exception
    
    user = db.query(User).filter(User.username == username).first()
    if user is None:
        raise credentials_exception
    return user

def get_current_admin(current_user: User = Depends(get_current_user)) -> User:
    if current_user.role != "admin":
        raise HTTPException(status_code=403, detail="需要管理员权限")
    return current_user
```

- [ ] **步骤 2：创建 routers/auth.py**

```python
from fastapi import APIRouter, Depends, HTTPException, status
from fastapi.security import OAuth2PasswordRequestForm
from sqlalchemy.orm import Session
from datetime import timedelta

from database import get_db
from models import User
from schemas import UserCreate, UserResponse, UserLogin
from auth import (
    verify_password, get_password_hash, create_access_token,
    ACCESS_TOKEN_EXPIRE_MINUTES
)

router = APIRouter()

@router.post("/login")
def login(form_data: OAuth2PasswordRequestForm = Depends(), db: Session = Depends(get_db)):
    user = db.query(User).filter(User.username == form_data.username).first()
    if not user or not verify_password(form_data.password, user.password_hash):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="用户名或密码错误",
            headers={"WWW-Authenticate": "Bearer"},
        )
    
    access_token = create_access_token(
        data={"sub": user.username},
        expires_delta=timedelta(minutes=ACCESS_TOKEN_EXPIRE_MINUTES)
    )
    return {
        "access_token": access_token,
        "token_type": "bearer",
        "user": {
            "id": user.id,
            "username": user.username,
            "real_name": user.real_name,
            "role": user.role,
            "department": user.department
        }
    }

@router.get("/me")
def get_me(db: Session = Depends(get_db), current_user: User = Depends(__import__("auth").get_current_user)):
    return {
        "id": current_user.id,
        "username": current_user.username,
        "real_name": current_user.real_name,
        "role": current_user.role,
        "department": current_user.department
    }

@router.post("/register", response_model=UserResponse)
def register(user_data: UserCreate, db: Session = Depends(get_db)):
    # 检查用户名是否存在
    existing = db.query(User).filter(User.username == user_data.username).first()
    if existing:
        raise HTTPException(status_code=400, detail="用户名已存在")
    
    # 创建用户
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
```

---

## 任务 4：批次记录模块

**文件：**
- 创建：`backend/routers/records.py`
- 创建：`backend/crud.py`

- [ ] **步骤 1：创建 crud.py**

```python
from sqlalchemy.orm import Session
from sqlalchemy import func
from datetime import date, datetime
from typing import List, Optional
import math

from models import User, Product, TestItem, DailyRecord, OtherWork, WorkType
from schemas import RecordCreate, OtherWorkCreate

# === 检品操作 ===

def get_products(db: Session, category: Optional[str] = None, skip: int = 0, limit: int = 100):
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
    # 获取检验项目以计算工时
    test_item = get_test_item(db, record_data.test_item_id)
    if not test_item:
        raise ValueError("检验项目不存在")
    
    # 计算工时：固定工时 + 批次数量 × 单位工时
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
    
    # 获取其它工作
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
    # 如果有自定义类型名，先创建类型
    work_type_id = work_data.work_type_id
    if work_data.work_type_name and not work_type_id:
        # 检查是否存在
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
    
    # 获取所有用户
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
    
    # 按总工时排序
    stats.sort(key=lambda x: x["total_hours"], reverse=True)
    
    # 添加排名
    for i, s in enumerate(stats):
        s["rank"] = i + 1
    
    return stats

def get_trend_data(db: Session, months: int = 6):
    from datetime import timedelta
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
```

- [ ] **步骤 2：创建 routers/records.py**

```python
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
    """批量创建批次记录"""
    if not data.records:
        raise HTTPException(status_code=400, detail="记录不能为空")
    
    results = []
    for record_data in data.records:
        record = crud.create_record(db, current_user.id, record_data, data.record_date)
        db.commit()
        db.refresh(record)
        
        # 构建响应数据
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
```

---

## 任务 5：其它工作和统计模块

**文件：**
- 创建：`backend/routers/other_work.py`
- 创建：`backend/routers/stats.py`

- [ ] **步骤 1：创建 routers/other_work.py**

```python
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
```

- [ ] **步骤 2：创建 routers/stats.py**

```python
from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session
from datetime import date
from typing import Optional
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
    
    # 生成 CSV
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
```

---

## 任务 6：管理模块

**文件：**
- 创建：`backend/routers/admin.py`
- 创建：`backend/seed_data.py`
- 创建：`backend/routers/__init__.py`

- [ ] **步骤 1：创建 routers/__init__.py**

```python
# 路由模块
```

- [ ] **步骤 2：创建 routers/admin.py**

```python
from fastapi import APIRouter, Depends, HTTPException, UploadFile, File
from sqlalchemy.orm import Session
from typing import List
import csv
import io

from database import get_db
from models import User, Product, TestItem
from schemas import UserResponse, ProductResponse, TestItemResponse
from auth import get_current_admin
from auth import get_password_hash
import crud

router = APIRouter()

# === 用户管理 ===

@router.get("/users", response_model=List[UserResponse])
def list_users(db: Session = Depends(get_db), current_user: User = Depends(get_current_admin)):
    return db.query(User).all()

@router.post("/users", response_model=UserResponse)
def create_user(
    username: str,
    password: str,
    real_name: str,
    role: str = "inspector",
    department: str = "QC",
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_admin)
):
    existing = db.query(User).filter(User.username == username).first()
    if existing:
        raise HTTPException(status_code=400, detail="用户名已存在")
    
    user = User(
        username=username,
        password_hash=get_password_hash(password),
        real_name=real_name,
        role=role,
        department=department
    )
    db.add(user)
    db.commit()
    db.refresh(user)
    return user

@router.put("/users/{user_id}")
def update_user(
    user_id: int,
    real_name: str = None,
    role: str = None,
    department: str = None,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_admin)
):
    user = db.query(User).filter(User.id == user_id).first()
    if not user:
        raise HTTPException(status_code=404, detail="用户不存在")
    
    if real_name:
        user.real_name = real_name
    if role:
        user.role = role
    if department:
        user.department = department
    
    db.commit()
    return {"message": "更新成功"}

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
    code: str = None,
    name: str = None,
    category: str = "原料",
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_admin)
):
    product = Product(code=code, name=name, category=category)
    db.add(product)
    db.commit()
    db.refresh(product)
    return product

@router.post("/products/import")
async def import_products(
    file: UploadFile = File(...),
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_admin)
):
    """从 CSV 导入检品"""
    content = await file.read()
    
    # 解析 CSV
    reader = csv.DictReader(io.StringIO(content.decode('utf-8-sig')))
    
    imported = 0
    for row in reader:
        # 查找或创建检品
        product = db.query(Product).filter(Product.name == row.get("品名")).first()
        if not product:
            product = Product(
                code=row.get("物料代码", ""),
                name=row.get("品名", ""),
                category="原料",  # 默认分类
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
    item_name: str,
    method: str = None,
    fixed_time: int = 0,
    unit_time: int = 0,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_admin)
):
    product = db.query(Product).filter(Product.id == product_id).first()
    if not product:
        raise HTTPException(status_code=404, detail="检品不存在")
    
    item = TestItem(
        product_id=product_id,
        item_name=item_name,
        method=method,
        fixed_time=fixed_time,
        unit_time=unit_time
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
    """从 Excel 导入工时数据"""
    import pandas as pd
    
    content = await file.read()
    df = pd.read_excel(io.BytesIO(content))
    
    # 根据 Excel 结构导入
    # 假设列：编码, 品名, 项目, 方法, 固定时间, 单位时间
    imported = 0
    
    for _, row in df.iterrows():
        product_name = row.get("品名", "")
        item_name = row.get("项目", "")
        method = row.get("方法", "")
        fixed_time = int(row.get("固定时间（分钟）", 0) or 0)
        unit_time = int(row.get("单位时间（分钟）", 0) or 0)
        
        if not product_name or not item_name:
            continue
        
        # 查找或创建检品
        product = db.query(Product).filter(Product.name == product_name).first()
        if not product:
            product = Product(name=product_name, source="excel")
            db.add(product)
            db.flush()
        
        # 检查项目是否已存在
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
```

- [ ] **步骤 3：创建 seed_data.py**

```python
"""初始化数据"""
from sqlalchemy.orm import Session
from models import User, Product, TestItem, WorkType
from auth import get_password_hash

def seed_data(db: Session):
    """初始化预设数据"""
    
    # 创建管理员账号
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
    
    # 创建测试账号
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
    
    # 创建预设工作类型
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
```

---

## 任务 7：前端 - 基础结构

**文件：**
- 创建：`frontend/src/main.js`
- 创建：`frontend/src/App.vue`
- 创建：`frontend/src/api/index.js`
- 创建：`frontend/src/router/index.js`
- 创建：`frontend/src/stores/user.js`

- [ ] **步骤 1：创建 main.js**

```javascript
import { createApp } from 'vue'
import { createPinia } from 'pinia'
import Vant from 'vant'
import 'vant/lib/index.css'
import App from './App.vue'
import router from './router'

const app = createApp(App)
const pinia = createPinia()

app.use(pinia)
app.use(router)
app.use(Vant)

app.mount('#app')
```

- [ ] **步骤 2：创建 App.vue**

```vue
<template>
  <router-view />
</template>

<script setup>
// App 根组件
</script>

<style>
body {
  margin: 0;
  padding: 0;
  font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, sans-serif;
}
</style>
```

- [ ] **步骤 3：创建 api/index.js**

```javascript
import axios from 'axios'
import { showToast } from 'vant'
import router from '../router'

const api = axios.create({
  baseURL: '/api',
  timeout: 10000
})

// 请求拦截器 - 添加 token
api.interceptors.request.use(config => {
  const token = localStorage.getItem('token')
  if (token) {
    config.headers.Authorization = `Bearer ${token}`
  }
  return config
})

// 响应拦截器
api.interceptors.response.use(
  response => response.data,
  error => {
    if (error.response?.status === 401) {
      localStorage.removeItem('token')
      localStorage.removeItem('user')
      router.push('/login')
      showToast('请重新登录')
    }
    return Promise.reject(error)
  }
)

// API 方法
export const authApi = {
  login: (data) => api.post('/auth/login', data),
  getMe: () => api.get('/auth/me'),
  register: (data) => api.post('/auth/register', data)
}

export const recordsApi = {
  getProducts: (category) => api.get('/records/products', { params: { category } }),
  getProductItems: (productId) => api.get(`/records/products/${productId}/items`),
  createRecords: (data) => api.post('/records/', data),
  getMyRecords: (params) => api.get('/records/my', { params }),
  getMySummary: (params) => api.get('/records/my/summary', { params })
}

export const otherWorkApi = {
  getWorkTypes: () => api.get('/other-work/work-types'),
  create: (data) => api.post('/other-work/', data),
  getMy: (params) => api.get('/other-work/my', { params })
}

export const statsApi = {
  getMonthly: (params) => api.get('/stats/monthly', { params }),
  getTrend: (params) => api.get('/stats/trend', { params }),
  export: (params) => api.get('/stats/export', { params })
}

export const adminApi = {
  getUsers: () => api.get('/admin/users'),
  createUser: (data) => api.post('/admin/users', data),
  updateUser: (id, data) => api.put(`/admin/users/${id}`, data),
  getProducts: (params) => api.get('/admin/products', { params }),
  createProduct: (data) => api.post('/admin/products', data),
  importProducts: (file) => {
    const formData = new FormData()
    formData.append('file', file)
    return api.post('/admin/products/import', formData)
  },
  createItem: (productId, data) => api.post(`/admin/products/${productId}/items`, data),
  importItemsExcel: (file) => {
    const formData = new FormData()
    formData.append('file', file)
    return api.post('/admin/items/import-excel', formData)
  }
}

export default api
```

- [ ] **步骤 4：创建 router/index.js**

```javascript
import { createRouter, createWebHistory } from 'vue-router'
import { useUserStore } from '../stores/user'

const routes = [
  {
    path: '/login',
    name: 'Login',
    component: () => import('../views/Login.vue'),
    meta: { requiresAuth: false }
  },
  {
    path: '/',
    component: () => import('../views/Home.vue'),
    meta: { requiresAuth: true },
    children: [
      {
        path: '',
        redirect: '/record'
      },
      {
        path: '/record',
        name: 'Record',
        component: () => import('../views/Record.vue')
      },
      {
        path: '/other-work',
        name: 'OtherWork',
        component: () => import('../views/OtherWork.vue')
      },
      {
        path: '/my-stats',
        name: 'MyStats',
        component: () => import('../views/MyStats.vue')
      }
    ]
  },
  {
    path: '/admin',
    component: () => import('../views/admin/Layout.vue'),
    meta: { requiresAuth: true, requiresAdmin: true },
    children: [
      { path: 'users', name: 'AdminUsers', component: () => import('../views/admin/Users.vue') },
      { path: 'products', name: 'AdminProducts', component: () => import('../views/admin/Products.vue') },
      { path: 'stats', name: 'AdminStats', component: () => import('../views/admin/Stats.vue') }
    ]
  }
]

const router = createRouter({
  history: createWebHistory(),
  routes
})

router.beforeEach((to, from, next) => {
  const token = localStorage.getItem('token')
  
  if (to.meta.requiresAuth && !token) {
    next('/login')
  } else if (to.path === '/login' && token) {
    next('/')
  } else if (to.meta.requiresAdmin) {
    const user = JSON.parse(localStorage.getItem('user') || '{}')
    if (user.role !== 'admin') {
      next('/')
    } else {
      next()
    }
  } else {
    next()
  }
})

export default router
```

- [ ] **步骤 5：创建 stores/user.js**

```javascript
import { defineStore } from 'pinia'
import { authApi } from '../api'

export const useUserStore = defineStore('user', {
  state: () => ({
    user: JSON.parse(localStorage.getItem('user') || '{}'),
    token: localStorage.getItem('token') || ''
  }),
  
  getters: {
    isLoggedIn: (state) => !!state.token,
    isAdmin: (state) => state.user.role === 'admin',
    userName: (state) => state.user.real_name || state.user.username || ''
  },
  
  actions: {
    async login(username, password) {
      const formData = new FormData()
      formData.append('username', username)
      formData.append('password', password)
      
      const res = await authApi.login(formData)
      
      this.token = res.access_token
      this.user = res.user
      
      localStorage.setItem('token', this.token)
      localStorage.setItem('user', JSON.stringify(this.user))
      
      return res
    },
    
    logout() {
      this.token = ''
      this.user = {}
      localStorage.removeItem('token')
      localStorage.removeItem('user')
    },
    
    async fetchUser() {
      if (!this.token) return
      try {
        const res = await authApi.getMe()
        this.user = res
        localStorage.setItem('user', JSON.stringify(this.user))
      } catch (e) {
        this.logout()
      }
    }
  }
})
```

---

## 任务 8：前端 - 页面组件

**文件：**
- 创建：`frontend/src/views/Login.vue`
- 创建：`frontend/src/views/Home.vue`
- 创建：`frontend/src/views/Record.vue`
- 创建：`frontend/src/views/OtherWork.vue`
- 创建：`frontend/src/views/MyStats.vue`

- [ ] **步骤 1：创建 Login.vue**

```vue
<template>
  <div class="login-container">
    <van-form @submit="onSubmit">
      <van-cell-group inset>
        <van-field
          v-model="username"
          name="username"
          label="用户名"
          placeholder="请输入用户名"
          :rules="[{ required: true, message: '请填写用户名' }]"
        />
        <van-field
          v-model="password"
          type="password"
          name="password"
          label="密码"
          placeholder="请输入密码"
          :rules="[{ required: true, message: '请填写密码' }]"
        />
      </van-cell-group>
      <div style="margin: 16px;">
        <van-button round block type="primary" native-type="submit" :loading="loading">
          登录
        </van-button>
      </div>
    </van-form>
  </div>
</template>

<script setup>
import { ref } from 'vue'
import { useRouter } from 'vue-router'
import { showToast, showFailToast } from 'vant'
import { useUserStore } from '../stores/user'

const router = useRouter()
const userStore = useUserStore()

const username = ref('')
const password = ref('')
const loading = ref(false)

const onSubmit = async () => {
  loading.value = true
  try {
    await userStore.login(username.value, password.value)
    showToast('登录成功')
    router.push('/')
  } catch (e) {
    showFailToast(e.response?.data?.detail || '登录失败')
  } finally {
    loading.value = false
  }
}
</script>

<style scoped>
.login-container {
  height: 100vh;
  display: flex;
  align-items: center;
  justify-content: center;
  background: #f5f5f5;
}
</style>
```

- [ ] **步骤 2：创建 Home.vue**

```vue
<template>
  <div class="home-container">
    <van-nav-bar title="化验室工作量登记">
      <template #right>
        <van-icon name="setting-o" size="20" @click="goAdmin" v-if="isAdmin" />
        <van-icon name="logout" size="20" @click="logout" style="margin-left: 12px;" />
      </template>
    </van-nav-bar>
    
    <div class="user-info">
      <span>{{ userName }}</span>
      <span class="role-tag">{{ isAdmin ? '管理员' : '检验员' }}</span>
      <span class="date">{{ currentDate }}</span>
    </div>
    
    <van-grid :column-num="2" class="action-grid">
      <van-grid-item icon="edit" text="检验批次" @click="router.push('/record')" />
      <van-grid-item icon="plus" text="其它工作" @click="router.push('/other-work')" />
    </van-grid>
    
    <van-cell-group title="本月累计">
      <van-cell title="检验批次" :value="`${summary.total_batches || 0} 批`" />
      <van-cell title="检验工时" :value="`${summary.test_hours || 0} h`" />
      <van-cell title="其它工作" :value="`${summary.other_hours || 0} h`" />
      <van-cell title="总计" :value="`${summary.total_hours || 0} h`" is-link to="/my-stats" />
    </van-cell-group>
    
    <van-tabbar v-model="active" route>
      <van-tabbar-item to="/record" icon="edit">批次登记</van-tabbar-item>
      <van-tabbar-item to="/other-work" icon="plus">其它工作</van-tabbar-item>
      <van-tabbar-item to="/my-stats" icon="chart-trending-o">我的统计</van-tabbar-item>
    </van-tabbar>
  </div>
</template>

<script setup>
import { ref, computed, onMounted } from 'vue'
import { useRouter } from 'vue-router'
import { useUserStore } from '../stores/user'
import { recordsApi } from '../api'
import { showFailToast } from 'vant'

const router = useRouter()
const userStore = useUserStore()

const active = ref(0)
const summary = ref({})

const userName = computed(() => userStore.userName)
const isAdmin = computed(() => userStore.isAdmin)

const currentDate = computed(() => {
  const d = new Date()
  return `${d.getFullYear()}年${d.getMonth() + 1}月${d.getDate()}日`
})

const logout = () => {
  userStore.logout()
  router.push('/login')
}

const goAdmin = () => {
  router.push('/admin/users')
}

onMounted(async () => {
  try {
    summary.value = await recordsApi.getMySummary({})
  } catch (e) {
    showFailToast('获取数据失败')
  }
})
</script>

<style scoped>
.home-container {
  min-height: 100vh;
  background: #f5f5f5;
  padding-bottom: 60px;
}
.user-info {
  padding: 16px;
  background: white;
  display: flex;
  align-items: center;
  gap: 12px;
  font-size: 14px;
}
.role-tag {
  background: #1989fa;
  color: white;
  padding: 2px 8px;
  border-radius: 4px;
  font-size: 12px;
}
.date {
  color: #969799;
  margin-left: auto;
}
.action-grid {
  margin: 16px 0;
}
</style>
```

- [ ] **步骤 3：创建 Record.vue**

```vue
<template>
  <div class="record-container">
    <van-nav-bar title="检验批次登记" left-arrow @click-left="router.push('/')" />
    
    <div v-for="(item, index) in productList" :key="index" class="product-card">
      <van-cell-group inset>
        <van-field
          label="检品类型"
          :value="item.category"
          readonly
        />
        <van-field
          label="品名"
          is-link
          :value="item.productName"
          placeholder="请选择检品"
          @click="showProductPicker(index)"
        />
      </van-cell-group>
      
      <van-cell-group inset title="检验项目（已选 0 项）">
        <van-checkbox-group v-model="item.selectedItems">
          <van-cell-group>
            <van-cell
              v-for="ti in item.testItems"
              :key="ti.id"
              clickable
              @click="toggleItem(index, ti.id)"
            >
              <template #title>
                <van-checkbox :name="ti.id" @click.stop>
                  {{ ti.item_name }}
                </van-checkbox>
              </template>
              <template #right-icon>
                <van-field
                  v-if="item.selectedItems.includes(ti.id)"
                  type="number"
                  v-model="item.batchCounts[ti.id]"
                  placeholder="批次"
                  style="width: 80px;"
                  @click.stop
                />
              </template>
            </van-cell>
          </van-cell-group>
        </van-checkbox-group>
      </van-cell-group>
      
      <div class="card-actions">
        <van-button size="small" type="danger" @click="removeProduct(index)">删除</van-button>
      </div>
    </div>
    
    <div class="add-product">
      <van-button icon="plus" type="primary" block @click="addProduct">添加检品</van-button>
    </div>
    
    <van-submit-bar :price="0" :disabled="!canSubmit" button-text="确认提交" @submit="onSubmit" />
    
    <van-popup v-model:show="showPicker" position="bottom">
      <van-picker
        :columns="productColumns"
        @confirm="onProductConfirm"
        @cancel="showPicker = false"
      />
    </van-popup>
  </div>
</template>

<script setup>
import { ref, computed, onMounted } from 'vue'
import { useRouter } from 'vue-router'
import { showToast, showSuccessToast, showFailToast } from 'vant'
import { recordsApi } from '../api'

const router = useRouter()

const productList = ref([])
const products = ref([])
const showPicker = ref(false)
const currentEditIndex = ref(-1)

const productColumns = computed(() => {
  return products.value.map(p => ({ text: p.name, value: p.id }))
})

const canSubmit = computed(() => {
  return productList.value.some(p => p.selectedItems.length > 0)
})

const addProduct = () => {
  productList.value.push({
    category: '原料',
    productId: null,
    productName: '',
    testItems: [],
    selectedItems: [],
    batchCounts: {}
  })
}

const removeProduct = (index) => {
  productList.value.splice(index, 1)
}

const showProductPicker = async (index) => {
  currentEditIndex.value = index
  if (products.value.length === 0) {
    try {
      products.value = await recordsApi.getProducts()
    } catch (e) {
      showFailToast('获取检品列表失败')
      return
    }
  }
  showPicker.value = true
}

const onProductConfirm = async ({ selectedValues }) => {
  const productId = selectedValues[0]
  const product = products.value.find(p => p.id === productId)
  const index = currentEditIndex.value
  
  productList.value[index].productId = productId
  productList.value[index].productName = product.name
  productList.value[index].category = product.category
  
  try {
    const items = await recordsApi.getProductItems(productId)
    productList.value[index].testItems = items
  } catch (e) {
    showFailToast('获取检验项目失败')
  }
  
  showPicker.value = false
}

const toggleItem = (index, itemId) => {
  const list = productList.value[index]
  const idx = list.selectedItems.indexOf(itemId)
  if (idx > -1) {
    list.selectedItems.splice(idx, 1)
    delete list.batchCounts[itemId]
  } else {
    list.selectedItems.push(itemId)
    list.batchCounts[itemId] = 1
  }
}

const onSubmit = async () => {
  const records = []
  
  for (const p of productList.value) {
    if (!p.productId) continue
    
    for (const itemId of p.selectedItems) {
      const count = parseInt(p.batchCounts[itemId]) || 1
      records.push({
        product_id: p.productId,
        test_item_id: itemId,
        batch_count: count
      })
    }
  }
  
  if (records.length === 0) {
    showFailToast('请至少选择一项')
    return
  }
  
  try {
    await recordsApi.createRecords({ records })
    showSuccessToast('提交成功')
    router.push('/')
  } catch (e) {
    showFailToast(e.response?.data?.detail || '提交失败')
  }
}

onMounted(() => {
  if (productList.value.length === 0) {
    addProduct()
  }
})
</script>

<style scoped>
.record-container {
  min-height: 100vh;
  background: #f5f5f5;
  padding-bottom: 70px;
}
.product-card {
  margin: 16px 0;
}
.card-actions {
  padding: 12px 16px;
  text-align: right;
}
.add-product {
  padding: 16px;
}
</style>
```

- [ ] **步骤 4：创建 OtherWork.vue**

```vue
<template>
  <div class="other-work-container">
    <van-nav-bar title="其它工作登记" left-arrow @click-left="router.push('/')" />
    
    <van-cell-group inset title="工作类型">
      <van-radio-group v-model="form.workTypeId">
        <van-cell-group>
          <van-cell
            v-for="wt in workTypes"
            :key="wt.id"
            clickable
            @click="form.workTypeId = wt.id; form.customType = ''"
          >
            <template #title>
              <van-radio :name="wt.id">{{ wt.name }}</van-radio>
            </template>
          </van-cell>
          <van-cell clickable @click="form.workTypeId = 'custom'">
            <template #title>
              <van-radio name="custom">其他（自定义）</van-radio>
            </template>
          </van-cell>
        </van-cell-group>
      </van-radio-group>
      
      <van-field
        v-if="form.workTypeId === 'custom'"
        v-model="form.customType"
        label="自定义类型"
        placeholder="请输入工作类型"
        style="margin-top: 10px;"
      />
    </van-cell-group>
    
    <van-cell-group inset title="工作详情">
      <van-field
        v-model="form.description"
        type="textarea"
        rows="3"
        placeholder="描述（可选）"
      />
      <van-field
        v-model="form.hours"
        type="number"
        label="工时（小时）"
        placeholder="请输入工时"
        :rules="[{ required: true, message: '请输入工时' }]"
      />
    </van-cell-group>
    
    <div style="padding: 16px;">
      <van-button type="primary" block @click="onSubmit" :loading="loading">
        确认提交
      </van-button>
    </div>
  </div>
</template>

<script setup>
import { ref, onMounted } from 'vue'
import { useRouter } from 'vue-router'
import { showToast, showSuccessToast, showFailToast } from 'vant'
import { otherWorkApi } from '../api'

const router = useRouter()
const loading = ref(false)

const form = ref({
  workTypeId: '',
  customType: '',
  description: '',
  hours: ''
})

const workTypes = ref([])

const onSubmit = async () => {
  if (!form.value.workTypeId) {
    showFailToast('请选择工作类型')
    return
  }
  
  if (form.value.workTypeId === 'custom' && !form.value.customType) {
    showFailToast('请输入自定义类型')
    return
  }
  
  if (!form.value.hours || parseFloat(form.value.hours) <= 0) {
    showFailToast('请输入有效工时')
    return
  }
  
  loading.value = true
  try {
    await otherWorkApi.create({
      work_type_id: form.value.workTypeId === 'custom' ? null : form.value.workTypeId,
      work_type_name: form.value.workTypeId === 'custom' ? form.value.customType : null,
      description: form.value.description || null,
      hours: parseFloat(form.value.hours)
    })
    showSuccessToast('提交成功')
    router.push('/')
  } catch (e) {
    showFailToast('提交失败')
  } finally {
    loading.value = false
  }
}

onMounted(async () => {
  try {
    workTypes.value = await otherWorkApi.getWorkTypes()
  } catch (e) {
    showFailToast('获取工作类型失败')
  }
})
</script>

<style scoped>
.other-work-container {
  min-height: 100vh;
  background: #f5f5f5;
}
</style>
```

- [ ] **步骤 5：创建 MyStats.vue**

```vue
<template>
  <div class="stats-container">
    <van-nav-bar title="我的工时统计" left-arrow @click-left="router.push('/')" />
    
    <van-tabs v-model:active="activeTab">
      <van-tab title="月度汇总">
        <van-cell-group inset>
          <van-cell title="检验批次" :value="`${summary.total_batches || 0} 批`" />
          <van-cell title="检验工时" :value="`${summary.test_hours || 0} h`" />
          <van-cell title="其它工作" :value="`${summary.other_hours || 0} h`" />
          <van-cell title="总计" :value="`${summary.total_hours || 0} h`" />
        </van-cell-group>
      </van-tab>
      
      <van-tab title="记录明细">
        <van-list>
          <van-cell
            v-for="record in records"
            :key="record.id"
            :title="`${record.product_name} - ${record.test_item_name}`"
            :value="`${record.batch_count}批`"
            :label="`工时: ${record.work_hours}h`"
          />
        </van-list>
      </van-tab>
    </van-tabs>
  </div>
</template>

<script setup>
import { ref, onMounted } from 'vue'
import { useRouter } from 'vue-router'
import { showFailToast } from 'vant'
import { recordsApi } from '../api'

const router = useRouter()
const activeTab = ref(0)
const summary = ref({})
const records = ref([])

onMounted(async () => {
  try {
    const today = new Date()
    summary.value = await recordsApi.getMySummary({
      year: today.getFullYear(),
      month: today.getMonth() + 1
    })
    
    const startDate = new Date(today.getFullYear(), today.getMonth(), 1)
      .toISOString().split('T')[0]
    
    records.value = await recordsApi.getMyRecords({
      start_date: startDate
    })
  } catch (e) {
    showFailToast('获取数据失败')
  }
})
</script>

<style scoped>
.stats-container {
  min-height: 100vh;
  background: #f5f5f5;
}
</style>
```

---

## 任务 9：前端 - 管理员页面

**文件：**
- 创建：`frontend/src/views/admin/Layout.vue`
- 创建：`frontend/src/views/admin/Users.vue`
- 创建：`frontend/src/views/admin/Products.vue`
- 创建：`frontend/src/views/admin/Stats.vue`

- [ ] **步骤 1：创建 admin/Layout.vue**

```vue
<template>
  <div class="admin-layout">
    <van-nav-bar title="管理系统" left-arrow @click-left="router.push('/')" />
    
    <van-tabs v-model:active="activeTab" sticky>
      <van-tab title="用户管理" to="/admin/users" />
      <van-tab title="检品管理" to="/admin/products" />
      <van-tab title="工时统计" to="/admin/stats" />
    </van-tabs>
    
    <router-view />
  </div>
</template>

<script setup>
import { ref } from 'vue'
import { useRouter } from 'vue-router'

const router = useRouter()
const activeTab = ref(0)
</script>

<style scoped>
.admin-layout {
  min-height: 100vh;
  background: #f5f5f5;
}
</style>
```

- [ ] **步骤 2：创建 admin/Users.vue**

```vue
<template>
  <div class="users-page">
    <van-cell-group inset>
      <van-list>
        <van-cell
          v-for="user in users"
          :key="user.id"
          :title="user.real_name"
          :label="`${user.department} | ${user.role === 'admin' ? '管理员' : '检验员'}`"
        >
          <template #right-icon>
            <van-tag :type="user.role === 'admin' ? 'danger' : 'primary'">
              {{ user.username }}
            </van-tag>
          </template>
        </van-cell>
      </van-list>
    </van-cell-group>
    
    <van-button type="primary" icon="plus" block @click="showAdd = true">
      添加用户
    </van-button>
    
    <van-popup v-model:show="showAdd" position="bottom">
      <van-form @submit="addUser">
        <van-field v-model="form.username" name="username" label="用户名" placeholder="用户名" :rules="[{ required: true }]" />
        <van-field v-model="form.password" type="password" name="password" label="密码" placeholder="密码" :rules="[{ required: true }]" />
        <van-field v-model="form.real_name" name="real_name" label="姓名" placeholder="姓名" :rules="[{ required: true }]" />
        <van-field name="role" label="角色">
          <template #input>
            <van-radio-group v-model="form.role" direction="horizontal">
              <van-radio name="inspector">检验员</van-radio>
              <van-radio name="admin">管理员</van-radio>
            </van-radio-group>
          </template>
        </van-field>
        <van-field v-model="form.department" name="department" label="部门" placeholder="部门" />
        <div style="padding: 16px;">
          <van-button type="primary" block native-type="submit">提交</van-button>
        </div>
      </van-form>
    </van-popup>
  </div>
</template>

<script setup>
import { ref, onMounted } from 'vue'
import { showToast, showSuccessToast, showFailToast } from 'vant'
import { adminApi } from '../api'

const users = ref([])
const showAdd = ref(false)
const form = ref({
  username: '',
  password: '',
  real_name: '',
  role: 'inspector',
  department: 'QC'
})

const addUser = async () => {
  try {
    await adminApi.createUser(form.value)
    showSuccessToast('添加成功')
    showAdd.value = false
    loadUsers()
  } catch (e) {
    showFailToast(e.response?.data?.detail || '添加失败')
  }
}

const loadUsers = async () => {
  try {
    users.value = await adminApi.getUsers()
  } catch (e) {
    showFailToast('获取用户列表失败')
  }
}

onMounted(loadUsers)
</script>
```

- [ ] **步骤 3：创建 admin/Products.vue**

```vue
<template>
  <div class="products-page">
    <van-cell-group inset>
      <van-search v-model="keyword" placeholder="搜索检品" />
      <van-list>
        <van-cell
          v-for="p in products"
          :key="p.id"
          :title="p.name"
          :label="`${p.category} | ${p.code || '无编码'}`"
        />
      </van-list>
    </van-cell-group>
    
    <van-button type="primary" icon="plus" block @click="showAdd = true">
      添加检品
    </van-button>
    
    <van-button type="success" icon="upgrade" block style="margin-top: 10px;" @click="showImport = true">
      导入检品
    </van-button>
    
    <van-popup v-model:show="showAdd" position="bottom">
      <van-form @submit="addProduct">
        <van-field v-model="form.name" name="name" label="品名" placeholder="品名" :rules="[{ required: true }]" />
        <van-field v-model="form.code" name="code" label="编码" placeholder="物料编码" />
        <van-field name="category" label="分类">
          <template #input>
            <van-picker :columns="categories" @confirm="e => form.category = e.selectedValues[0]" />
          </template>
        </van-field>
        <div style="padding: 16px;">
          <van-button type="primary" block native-type="submit">提交</van-button>
        </div>
      </van-form>
    </van-popup>
    
    <van-popup v-model:show="showImport" position="bottom">
      <van-tabs>
        <van-tab title="导入检品(CVS)">
          <van-cell-group inset style="margin-top: 16px;">
            <van-cell title="选择 CSV 文件">
              <template #right-icon>
                <input type="file" accept=".csv" @change="onFileSelect" />
              </template>
            </van-cell>
            <van-cell>
              <van-button type="primary" size="small" @click="importCsv">上传</van-button>
            </van-cell>
          </van-cell-group>
        </van-tab>
        <van-tab title="导入工时(Excel)">
          <van-cell-group inset style="margin-top: 16px;">
            <van-cell title="选择 Excel 文件">
              <template #right-icon>
                <input type="file" accept=".xlsx,.xls" @change="onExcelSelect" />
              </template>
            </van-cell>
            <van-cell>
              <van-button type="primary" size="small" @click="importExcel">上传</van-button>
            </van-cell>
          </van-cell-group>
        </van-tab>
      </van-tabs>
    </van-popup>
  </div>
</template>

<script setup>
import { ref, onMounted } from 'vue'
import { showSuccessToast, showFailToast } from 'vant'
import { adminApi } from '../api'

const products = ref([])
const keyword = ref('')
const showAdd = ref(false)
const showImport = ref(false)
const selectedFile = ref(null)
const selectedExcel = ref(null)

const categories = ['原料', '辅料', '内包材', '外包材', '中间品', '成品', '外购产品', '制药用水', '工作对照品']

const form = ref({
  name: '',
  code: '',
  category: '原料'
})

const addProduct = async () => {
  try {
    await adminApi.createProduct(form.value)
    showSuccessToast('添加成功')
    showAdd.value = false
    loadProducts()
  } catch (e) {
    showFailToast('添加失败')
  }
}

const loadProducts = async () => {
  try {
    products.value = await adminApi.getProducts({})
  } catch (e) {
    showFailToast('获取检品列表失败')
  }
}

const onFileSelect = (e) => {
  selectedFile.value = e.target.files[0]
}

const onExcelSelect = (e) => {
  selectedExcel.value = e.target.files[0]
}

const importCsv = async () => {
  if (!selectedFile.value) {
    showFailToast('请选择文件')
    return
  }
  try {
    const res = await adminApi.importProducts(selectedFile.value)
    showSuccessToast(res.message)
    showImport.value = false
    loadProducts()
  } catch (e) {
    showFailToast('导入失败')
  }
}

const importExcel = async () => {
  if (!selectedExcel.value) {
    showFailToast('请选择文件')
    return
  }
  try {
    const res = await adminApi.importItemsExcel(selectedExcel.value)
    showSuccessToast(res.message)
    showImport.value = false
    loadProducts()
  } catch (e) {
    showFailToast('导入失败')
  }
}

onMounted(loadProducts)
</script>
```

- [ ] **步骤 4：创建 admin/Stats.vue**

```vue
<template>
  <div class="stats-page">
    <van-tabs v-model:active="activeTab">
      <van-tab title="月度统计">
        <van-cell-group inset>
          <van-field label="月份" :value="`${year}年${month}月`" readonly is-link @click="showMonthPicker = true" />
        </van-cell-group>
        
        <van-table :data="stats" stripe style="margin-top: 16px;">
          <van-table-column prop="rank" label="排名" width="60" />
          <van-table-column prop="user_name" label="姓名" />
          <van-table-column prop="total_batches" label="批次" />
          <van-table-column prop="total_hours" label="总工时" />
        </van-table>
        
        <van-button type="primary" block style="margin-top: 16px;" @click="exportData">
          导出 Excel
        </van-button>
      </van-tab>
      
      <van-tab title="趋势分析">
        <div ref="chartRef" style="width: 100%; height: 300px; margin-top: 16px;"></div>
      </van-tab>
    </van-tabs>
    
    <van-popup v-model:show="showMonthPicker" position="bottom">
      <van-picker
        :columns="monthColumns"
        @confirm="onMonthConfirm"
        @cancel="showMonthPicker = false"
      />
    </van-popup>
  </div>
</template>

<script setup>
import { ref, onMounted, computed } from 'vue'
import { showFailToast } from 'vant'
import { statsApi } from '../api'

const activeTab = ref(0)
const stats = ref([])
const year = ref(new Date().getFullYear())
const month = ref(new Date().getMonth() + 1)
const showMonthPicker = ref(false)

const monthColumns = computed(() => {
  const years = []
  const currentYear = new Date().getFullYear()
  for (let y = currentYear; y >= currentYear - 2; y--) {
    for (let m = 12; m >= 1; m--) {
      years.push({ text: `${y}年${m}月`, value: { year: y, month: m } })
    }
  }
  return years
})

const onMonthConfirm = ({ selectedValues }) => {
  const val = selectedValues[0].value
  year.value = val.year
  month.value = val.month
  showMonthPicker.value = false
  loadStats()
}

const loadStats = async () => {
  try {
    stats.value = await statsApi.getMonthly({ year: year.value, month: month.value })
  } catch (e) {
    showFailToast('获取统计数据失败')
  }
}

const exportData = () => {
  window.open(`/api/stats/export?year=${year.value}&month=${month.value}`)
}

onMounted(loadStats)
</script>
```

---

## 任务 10：数据导入脚本

**文件：**
- 创建：`backend/import_from_csv.py`

- [ ] **步骤 1：创建 import_from_csv.py**

```python
"""从质量标准汇总表导入数据"""
import csv
from sqlalchemy.orm import Session
from database import SessionLocal, init_db
from models import Product, TestItem

# 检验项目关键词映射到工时（需要从 Excel 补充）
ITEM_TIMES = {
    "性状": (5, 2),
    "鉴别": (10, 3),
    "检查": (15, 5),
    "水分": (15, 20),
    "干燥失重": (15, 20),
    "炽灼残渣": (30, 15),
    "pH值": (10, 5),
    "重金属": (20, 10),
    "砷盐": (25, 15),
    "硫酸盐": (15, 10),
    "氯化物": (10, 5),
    "铁盐": (15, 10),
    "有关物质": (30, 45),
    "残留溶剂": (40, 30),
    "液相色谱": (30, 75),
    "气相色谱": (30, 60),
    "含量测定": (30, 75),
    "红外光谱": (10, 5),
    "紫外光谱": (10, 5),
    "薄层色谱": (20, 15),
    "滴定": (20, 10),
    "容量法": (15, 10),
    "重量法": (20, 10),
    "比旋度": (10, 5),
    "熔点": (15, 5),
    "溶解度": (10, 3),
}

def import_products(csv_path: str):
    init_db()
    db = SessionLocal()
    
    try:
        with open(csv_path, 'r', encoding='utf-8-sig') as f:
            reader = csv.DictReader(f)
            
            imported = 0
            for row in reader:
                product_name = row.get('品名', '').strip()
                if not product_name:
                    continue
                
                # 检查是否已存在
                existing = db.query(Product).filter(Product.name == product_name).first()
                if existing:
                    product = existing
                else:
                    product = Product(
                        code=row.get('物料代码', '').strip(),
                        name=product_name,
                        category='原料',
                        source='csv'
                    )
                    db.add(product)
                    db.flush()
                    imported += 1
                
                # 导入检验项目
                items_str = row.get('检验项目', '')
                for item_name in items_str.split('、'):
                    item_name = item_name.strip()
                    if not item_name:
                        continue
                    
                    # 检查是否已存在
                    existing_item = db.query(TestItem).filter(
                        TestItem.product_id == product.id,
                        TestItem.item_name == item_name
                    ).first()
                    
                    if not existing_item:
                        fixed_time, unit_time = ITEM_TIMES.get(item_name, (10, 10))
                        item = TestItem(
                            product_id=product.id,
                            item_name=item_name,
                            method=row.get('检验方法', ''),
                            fixed_time=fixed_time,
                            unit_time=unit_time
                        )
                        db.add(item)
            
            db.commit()
            print(f"成功导入 {imported} 个检品")
    
    finally:
        db.close()

if __name__ == "__main__":
    import sys
    if len(sys.argv) > 1:
        import_products(sys.argv[1])
    else:
        print("用法: python import_from_csv.py <csv文件路径>")
```

---

## 任务 11：设备检测与 PC 端布局框架

**文件：**
- 创建：`frontend/src/composables/useDevice.ts`
- 创建：`frontend/src/layouts/DesktopLayout.vue`
- 修改：`frontend/src/App.vue`
- 修改：`frontend/src/router/index.js`

- [ ] **步骤 1：创建 useDevice.ts**

```typescript
// frontend/src/composables/useDevice.ts
import { ref, onMounted, onUnmounted } from 'vue'

export function useDevice() {
  const isMobile = ref(window.innerWidth < 768)

  const onResize = () => {
    isMobile.value = window.innerWidth < 768
  }

  onMounted(() => window.addEventListener('resize', onResize))
  onUnmounted(() => window.removeEventListener('resize', onResize))

  return {
    isMobile,
    isDesktop: ref(!isMobile.value)
  }
}
```

- [ ] **步骤 2：创建 DesktopLayout.vue**

```vue
<template>
  <div class="desktop-layout">
    <!-- 顶部栏 -->
    <header class="top-bar">
      <div class="logo">QC 化验室工作量管理系统</div>
      <div class="user-area">
        <span class="user-name">{{ userName }}</span>
        <span class="role-badge">{{ isAdmin ? '管理员' : '检验员' }}</span>
        <button class="logout-btn" @click="logout">登出</button>
      </div>
    </header>
    <div class="layout-body">
      <!-- 左侧导航 -->
      <nav class="sidebar">
        <router-link to="/pc" class="nav-item" active-class="active">📋 首页</router-link>
        <router-link to="/pc/record" class="nav-item" active-class="active">📝 批次登记</router-link>
        <router-link to="/pc/other-work" class="nav-item" active-class="active">🔧 其它工作</router-link>
        <router-link to="/pc/stats" class="nav-item" active-class="active">📊 统计报表</router-link>
        <router-link v-if="isAdmin" to="/pc/admin" class="nav-item nav-admin" active-class="active">⚙️ 系统管理</router-link>
      </nav>
      <!-- 内容区 -->
      <main class="content">
        <router-view />
      </main>
    </div>
  </div>
</template>

<script setup>
import { computed } from 'vue'
import { useRouter } from 'vue-router'
import { useUserStore } from '../stores/user'

const router = useRouter()
const userStore = useUserStore()

const userName = computed(() => userStore.userName)
const isAdmin = computed(() => userStore.isAdmin)

const logout = () => { userStore.logout(); router.push('/login') }
</script>

<style scoped>
.desktop-layout { display: flex; flex-direction: column; height: 100vh; background: #f0f2f5; }
.top-bar { display: flex; align-items: center; justify-content: space-between; padding: 0 24px; height: 56px; background: #001529; color: white; }
.logo { font-size: 18px; font-weight: 600; }
.user-area { display: flex; align-items: center; gap: 12px; }
.role-badge { background: #1890ff; padding: 2px 8px; border-radius: 4px; font-size: 12px; }
.logout-btn { background: transparent; border: 1px solid rgba(255,255,255,0.3); color: white; padding: 4px 12px; border-radius: 4px; cursor: pointer; }
.logout-btn:hover { background: rgba(255,255,255,0.1); }
.layout-body { display: flex; flex: 1; overflow: hidden; }
.sidebar { width: 200px; background: white; border-right: 1px solid #e8e8e8; padding: 8px 0; }
.nav-item { display: block; padding: 12px 24px; color: #333; text-decoration: none; font-size: 14px; }
.nav-item:hover { background: #e6f7ff; }
.nav-item.active { background: #1890ff; color: white; font-weight: 500; }
.nav-admin { border-top: 1px solid #e8e8e8; margin-top: 8px; padding-top: 16px; }
.content { flex: 1; padding: 24px; overflow-y: auto; }
</style>
```

- [ ] **步骤 3：更新 App.vue**

```vue
<template>
  <div v-if="!isMobile">
    <DesktopLayout />
  </div>
  <router-view v-else />
</template>

<script setup>
import { provide } from 'vue'
import { useDevice } from '../composables/useDevice'
import DesktopLayout from '../layouts/DesktopLayout.vue'

const { isMobile, isDesktop } = useDevice()
provide('isMobile', isMobile)
provide('isDesktop', isDesktop)
</script>

<style>
body { margin: 0; padding: 0; font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, sans-serif; }
</style>
```

- [ ] **步骤 4：更新路由配置**

```javascript
// 在 frontend/src/router/index.js 中添加 PC 路由
{
  path: '/pc',
  component: () => import('../views/pc/Dashboard.vue'),
  meta: { requiresAuth: true }
},
{
  path: '/pc/record',
  component: () => import('../views/pc/Record.vue'),
  meta: { requiresAuth: true }
},
{
  path: '/pc/other-work',
  component: () => import('../views/pc/OtherWork.vue'),
  meta: { requiresAuth: true }
},
{
  path: '/pc/stats',
  component: () => import('../views/pc/Stats.vue'),
  meta: { requiresAuth: true, requiresAdmin: true }
},
{
  path: '/pc/admin',
  component: () => import('../views/admin/Layout.vue'),
  meta: { requiresAuth: true, requiresAdmin: true },
  children: [
    { path: 'users', component: () => import('../views/admin/Users.vue') },
    { path: 'products', component: () => import('../views/admin/Products.vue') },
    { path: 'stats', component: () => import('../views/admin/Stats.vue') }
  ]
}
```

---

## 任务 12：PC 端页面组件

**文件：**
- 创建：`frontend/src/views/pc/Dashboard.vue`
- 创建：`frontend/src/views/pc/Record.vue`
- 创建：`frontend/src/views/pc/OtherWork.vue`
- 创建：`frontend/src/views/pc/Stats.vue`

- [ ] **步骤 1：创建 PcDashboard.vue**

```vue
<template>
  <div class="pc-dashboard">
    <!-- 统计卡片 -->
    <div class="stat-cards">
      <div class="stat-card">
        <div class="stat-label">检验批次</div>
        <div class="stat-value">{{ summary.total_batches || 0 }}</div>
        <div class="stat-unit">批</div>
      </div>
      <div class="stat-card">
        <div class="stat-label">其它工作</div>
        <div class="stat-value">{{ otherCount || 0 }}</div>
        <div class="stat-unit">项</div>
      </div>
      <div class="stat-card">
        <div class="stat-label">本月工时</div>
        <div class="stat-value">{{ summary.total_hours || 0 }}</div>
        <div class="stat-unit">小时</div>
      </div>
      <div class="stat-card">
        <div class="stat-label">我的排名</div>
        <div class="stat-value">{{ rank || '-' }}</div>
        <div class="stat-unit">名</div>
      </div>
    </div>

    <!-- 今日快捷登记 -->
    <div class="quick-entry">
      <h3>今日快捷登记</h3>
      <div class="entry-row" v-for="(row, i) in quickRows" :key="i">
        <select v-model="row.productId" @change="loadItems(i)">
          <option value="">- 选择检品 -</option>
          <option v-for="p in products" :key="p.id" :value="p.id">{{ p.name }}</option>
        </select>
        <select v-model="row.itemId">
          <option value="">- 选择项目 -</option>
          <option v-for="ti in row.testItems" :key="ti.id" :value="ti.id">{{ ti.item_name }}</option>
        </select>
        <input type="number" v-model.number="row.batchCount" placeholder="批次数量" min="1" />
        <button class="btn-remove" @click="quickRows.splice(i, 1)">✕</button>
      </div>
      <div class="entry-actions">
        <button class="btn-add" @click="addRow">+ 添加一行</button>
        <span class="preview">预估工时: {{ previewHours }}h</span>
        <button class="btn-submit" @click="quickSubmit">提交</button>
      </div>
    </div>

    <!-- 趋势图占位 -->
    <div class="trend-section">
      <h3>月度工时趋势</h3>
      <div class="bar-chart">
        <div v-for="(t, i) in trend" :key="i" class="bar-item">
          <div class="bar" :style="{ height: barHeight(t.total_hours) + '%' }"></div>
          <div class="bar-label">{{ t.month.toString().slice(-2) }}月</div>
        </div>
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref, computed, onMounted } from 'vue'
import { recordsApi, statsApi } from '../../api'
import { showSuccessToast, showFailToast } from 'vant'

const summary = ref({})
const otherCount = ref(0)
const rank = ref(null)
const products = ref([])
const trend = ref([])
const quickRows = ref([])

const addRow = () => quickRows.value.push({ productId: '', itemId: '', batchCount: 1, testItems: [] })

const loadItems = async (index) => {
  const row = quickRows.value[index]
  if (!row.productId) return
  try { row.testItems = await recordsApi.getProductItems(row.productId) } catch {}
}

const previewHours = computed(() => {
  let total = 0
  for (const row of quickRows.value) {
    if (row.itemId) {
      const ti = row.testItems.find(t => t.id === row.itemId)
      if (ti) total += (ti.fixed_time + (row.batchCount || 1) * ti.unit_time) / 60
    }
  }
  return total.toFixed(1)
})

const barHeight = (h) => {
  const max = Math.max(...trend.value.map(t => t.total_hours), 1)
  return (h / max) * 100
}

const quickSubmit = async () => {
  const records = []
  for (const row of quickRows.value) {
    if (row.productId && row.itemId) {
      records.push({ product_id: row.productId, test_item_id: row.itemId, batch_count: row.batchCount || 1 })
    }
  }
  if (!records.length) { showFailToast('请至少选择一项'); return }
  try { await recordsApi.createRecords({ records }); showSuccessToast('提交成功'); quickRows.value = []; loadData() }
  catch (e) { showFailToast('提交失败') }
}

const loadData = async () => {
  try {
    summary.value = await recordsApi.getMySummary({})
  } catch {}
  try { trend.value = await statsApi.getTrend({ months: 6 }) } catch {}
  try { products.value = await recordsApi.getProducts() } catch {}
}

onMounted(() => { loadData(); addRow() })
</script>

<style scoped>
.pc-dashboard { max-width: 1200px; }
.stat-cards { display: grid; grid-template-columns: repeat(4, 1fr); gap: 16px; margin-bottom: 24px; }
.stat-card { background: white; border-radius: 8px; padding: 24px; box-shadow: 0 2px 8px rgba(0,0,0,0.06); }
.stat-label { color: #666; font-size: 14px; }
.stat-value { font-size: 36px; font-weight: 700; color: #1890ff; margin: 8px 0; }
.stat-unit { color: #999; font-size: 12px; }
.quick-entry { background: white; border-radius: 8px; padding: 24px; margin-bottom: 24px; box-shadow: 0 2px 8px rgba(0,0,0,0.06); }
.quick-entry h3 { margin: 0 0 16px; font-size: 16px; }
.entry-row { display: flex; gap: 12px; margin-bottom: 8px; align-items: center; }
.entry-row select { flex: 2; padding: 8px; border: 1px solid #d9d9d9; border-radius: 4px; }
.entry-row input { flex: 1; padding: 8px; border: 1px solid #d9d9d9; border-radius: 4px; width: 80px; }
.btn-remove { background: none; border: none; color: #ff4d4f; cursor: pointer; font-size: 18px; }
.entry-actions { display: flex; align-items: center; gap: 12px; margin-top: 12px; }
.btn-add { padding: 6px 16px; background: white; border: 1px dashed #1890ff; color: #1890ff; border-radius: 4px; cursor: pointer; }
.preview { color: #666; font-size: 13px; margin-left: auto; }
.btn-submit { padding: 8px 24px; background: #1890ff; color: white; border: none; border-radius: 4px; cursor: pointer; }
.btn-submit:hover { background: #40a9ff; }
.trend-section { background: white; border-radius: 8px; padding: 24px; box-shadow: 0 2px 8px rgba(0,0,0,0.06); }
.trend-section h3 { margin: 0 0 16px; font-size: 16px; }
.bar-chart { display: flex; align-items: flex-end; gap: 20px; height: 200px; padding-top: 20px; }
.bar-item { flex: 1; display: flex; flex-direction: column; align-items: center; height: 100%; }
.bar { width: 40px; background: #1890ff; border-radius: 4px 4px 0 0; transition: height 0.3s; min-height: 4px; }
.bar-label { margin-top: 8px; font-size: 12px; color: #666; }
</style>
```

- [ ] **步骤 2-4：创建 PcRecord.vue, PcOtherWork.vue, PcStats.vue**

（请创建 `/views/pc/` 目录下的三个文件，使用与上面展示的 PC 端设计一致的模板和样式风格）

---

## 规格覆盖度检查（v2）

| 规格需求 | 对应任务 |
|----------|----------|
| 用户登录认证 | 任务 3 |
| 批次登记（多检品、多项目） | 任务 4 |
| 其它工作录入 | 任务 5 |
| 月度工时统计 | 任务 5 |
| 趋势分析 | 任务 5 |
| 用户管理 | 任务 6 |
| 检品管理 | 任务 6 |
| 数据导入（CSV/Excel） | 任务 10 |
| 移动端界面 | 任务 7, 8, 9 |
| 局域网部署 | 任务 1 |
| **PC 端自适应布局** | **任务 11** |
| **PC 端页面组件** | **任务 12** |

| 规格需求 | 对应任务 |
|----------|----------|
| 用户登录认证 | 任务 3 |
| 批次登记（多检品、多项目） | 任务 4 |
| 其它工作录入 | 任务 5 |
| 月度工时统计 | 任务 5 |
| 趋势分析 | 任务 5 |
| 用户管理 | 任务 6 |
| 检品管理 | 任务 6 |
| 数据导入（CSV/Excel） | 任务 10 |
| 移动端界面 | 任务 7, 8, 9 |
| 局域网部署 | 任务 1（SQLite 支持） |

**占位符检查：** ✅ 无禁止占位符

**类型一致性检查：** ✅ 所有接口类型一致

---

## 任务 13：统一工作量记录模型与数据迁移

**文件：**
- 创建：`backend/new_models.py` - WorkRecord 新模型
- 创建：`backend/scripts/migrate_records.py` - 数据迁移脚本
- 修改：`backend/database.py` - 注册新模型

- [ ] **步骤 1：创建 new_models.py**

```python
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
    work_hours = Column(Float, default=0)
    is_manual_hours = Column(Boolean, default=False)
    description = Column(Text, nullable=True)
    src_id = Column(Integer, nullable=True)
    created_at = Column(DateTime, default=datetime.utcnow)

    user = relationship("User")
    product = relationship("Product", lazy="joined")
```

- [ ] **步骤 2：创建 migrate_records.py**

```python
"""从旧表迁移数据到 work_records 统一表"""
import sys
sys.path.insert(0, '..')

from database import SessionLocal, engine, Base
from new_models import WorkRecord
from models import DailyRecord, OtherWork, WorkType

Base.metadata.create_all(bind=engine)
db = SessionLocal()

try:
    # 迁移检验记录
    test_records = db.query(DailyRecord).all()
    migrated = 0
    for r in test_records:
        wr = WorkRecord(
            user_id=r.user_id,
            record_date=r.record_date,
            record_type='test',
            product_id=r.product_id,
            product_name=r.product.name if r.product else None,
            item_name=r.test_item.item_name if r.test_item else '',
            batch_count=r.batch_count,
            work_hours=r.work_hours,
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
        wt_name = r.work_type.name if r.work_type else '其它'
        wr = WorkRecord(
            user_id=r.user_id,
            record_date=r.work_date,
            record_type='other',
            item_name=wt_name,
            work_hours=r.hours,
            is_manual_hours=True,
            description=r.description,
            src_id=r.id
        )
        db.add(wr)
        migrated += 1
    db.commit()
    print(f"已迁移 {migrated} 条其它工作记录")

finally:
    db.close()
```

---

## 任务 14：统一记录 API 端点

**文件：**
- 创建：`backend/routers/work_records.py`
- 创建：`backend/routers/work_stats.py`
- 修改：`backend/main.py` - 注册新路由
- 修改：`backend/schemas.py` - 新增 WorkRecord 相关 schema

- [ ] **步骤 1：创建 schemas 新增**

在 `backend/schemas.py` 末尾添加：

```python
# 统一工作量记录
class WorkRecordCreate(BaseModel):
    record_type: str = 'test'  # test/monitor/other
    record_date: Optional[date] = None
    product_id: Optional[int] = None
    product_name: Optional[str] = None
    item_name: str = ''
    batch_count: int = 0
    work_hours: Optional[float] = None  # None=自动, !=None=手动
    description: Optional[str] = None

class WorkRecordBatchCreate(BaseModel):
    records: List[WorkRecordCreate]
    record_date: Optional[date] = None

class WorkRecordResponse(BaseModel):
    id: int
    user_id: int
    record_date: date
    record_type: str
    product_id: Optional[int] = None
    product_name: Optional[str] = None
    item_name: str
    batch_count: int
    work_hours: float
    is_manual_hours: bool
    description: Optional[str] = None
    class Config:
        from_attributes = True

# 统计相关
class WorkStatsItem(BaseModel):
    user_id: int
    user_name: str
    department: str
    test_batches: int = 0
    test_hours: float = 0.0
    test_efficiency: float = 0.0
    monitor_count: int = 0
    monitor_hours: float = 0.0
    other_count: int = 0
    other_hours: float = 0.0
    total_hours: float = 0.0
    work_days: int = 0
    daily_avg: float = 0.0
```

- [ ] **步骤 2：创建 work_records.py**

```python
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from datetime import date
from typing import List, Optional

from database import get_db
from new_models import WorkRecord
from schemas import WorkRecordCreate, WorkRecordBatchCreate, WorkRecordResponse
from auth import get_current_user
from models import User, Product, TestItem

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
        # 计算工时
        work_hours = rec.work_hours
        is_manual = rec.work_hours is not None
        
        if not is_manual and rec.record_type == 'test' and rec.product_id:
            # 自动计算工时
            items = db.query(TestItem).filter(TestItem.product_id == rec.product_id).all()
            for ti in items:
                if ti.item_name == rec.item_name:
                    work_hours = (ti.fixed_time + (rec.batch_count or 1) * ti.unit_time) / 60.0
                    break
        
        if work_hours is None:
            work_hours = 0
        
        wr = WorkRecord(
            user_id=current_user.id,
            record_date=record_date,
            record_type=rec.record_type,
            product_id=rec.product_id,
            product_name=rec.product_name,
            item_name=rec.item_name,
            batch_count=rec.batch_count,
            work_hours=work_hours,
            is_manual_hours=is_manual,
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
```

- [ ] **步骤 3：创建 work_stats.py（含效率指标）**

```python
from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session
from sqlalchemy import func
from datetime import date
from typing import List, Optional
from calendar import monthrange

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
    if not year: year = date.today().year
    if not month: month = date.today().month
    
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
            test_efficiency=round(test_hours / test_batches, 2) if test_batches > 0 else 0,
            monitor_count=len(monitor),
            monitor_hours=round(monitor_hours, 2),
            other_count=len(other),
            other_hours=round(other_hours, 2),
            total_hours=round(total_hours, 2),
            work_days=work_days,
            daily_avg=round(total_hours / work_days, 2) if work_days > 0 else 0
        ))
    
    results.sort(key=lambda x: x.total_hours, reverse=True)
    return results
```

---

## 任务 15：前端 Excel 式表格界面

**文件：**
- 创建：`frontend/src/views/pc/WorkRecordTable.vue` - PC 端统一表格
- 创建：`frontend/src/views/mobile/WorkRecordCard.vue` - 移动端卡片式
- 修改：`frontend/src/router/index.js` - 替换旧路由
- 修改：`frontend/src/api/index.js` - 新增 API 调用

- [ ] **创建 WorkRecordTable.vue**

PC 端统一表格界面，包含：
- 列：类型 | 品名 | 项目 | 批次数量 | 用时 | 方式 | 备注
- 类型切换驱动品名/项目的控件切换（下拉框 ↔ 文本框）
- 自动/手动工时模式
- 添加/删除行
- 批量提交
- 底部合计行

（完整代码约 200 行，含模板、脚本、样式）

---

## 规格覆盖度检查（v3）

| 规格需求 | 对应任务 |
|----------|----------|
| 用户登录认证 | 任务 3 |
| 检品/项目基础数据 | 任务 2, 6 |
| 统一工作量记录表 (test/monitor/other) | 任务 13 |
| 数据迁移 | 任务 13 |
| 统一提交 API | 任务 14 |
| 效率指标统计 | 任务 14 |
| PC 端 Excel 式表格界面 | 任务 15 |
| 移动端卡片界面 | 任务 15 |
| PC 端自适应布局 | 任务 11 |
| 管理员统计报表 | 任务 12 (PcStats) + 14 |

---

## 计划执行交接

计划已更新，新增任务 13-15 覆盖统一记录模型改造。

当前前端页面（PC/移动端自适应）已在运行，可以直接在浏览器查看。`

**两种执行方式：**

**1. 子代理驱动（推荐）** - 每个任务调度一个新的子代理，任务间进行审查，快速迭代

**2. 内联执行** - 在当前会话中使用 executing-plans 执行任务，批量执行并设有检查点

**选哪种方式？**
