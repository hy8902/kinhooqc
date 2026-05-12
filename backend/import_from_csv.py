"""从质量标准汇总表导入数据"""
import csv
from sqlalchemy.orm import Session
from database import SessionLocal, init_db
from models import Product, TestItem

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
                
                items_str = row.get('检验项目', '')
                for item_name in items_str.split('、'):
                    item_name = item_name.strip()
                    if not item_name:
                        continue
                    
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
