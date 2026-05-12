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
    record_date: Optional[date] = None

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
    work_type_name: Optional[str] = None
    description: Optional[str] = None
    hours: float
    work_date: Optional[date] = None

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

# ===== 统一工作量记录 (v2) =====

class WorkRecordCreate(BaseModel):
    record_type: str = 'test'
    record_date: Optional[date] = None
    product_id: Optional[int] = None
    product_name: Optional[str] = None
    item_name: str = ''
    batch_count: int = 0
    work_hours: float = 0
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
    description: Optional[str] = None
    class Config:
        from_attributes = True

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
    rank: int = 0
    work_days: int = 0
    daily_avg: float = 0.0
