"""
从质量标准文件名提取品名，导入到 products 表
文件名格式: QS-0101014-04 琥珀酸二钠质量标准.doc
预处理: 去掉编号前缀 + 去掉"质量标准"尾巴 → "琥珀酸二钠"
"""
import os
import re
import sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from database import SessionLocal, engine, Base
from models import Product

# 目录 → 品类的映射
CATEGORY_MAP = {
    '1-原料': '原料',
    '1-原料药': '原料',
    '2-中药材': '原料',
    '3-中药饮片': '原料',
    '4-注射剂': '原料',
    '5-口服制剂': '原料',
    '2-辅料': '辅料',
    '3-内包材': '内包材',
    '4-外包材': '外包材',
    '5-中间产品': '中间品',
    '6-成品': '成品',
    '6-成品\1-原料药': '成品',
    '6-成品\2-注射剂': '成品',
    '6-成品\3-口服制剂': '成品',
    '6-成品\4-外用制剂': '成品',
    '7-外购产品': '外购产品',
    '8-制药用水': '制药用水',
    '9-工作对照品': '工作对照品',
    '11-试剂': '试剂',
}

def extract_product_name(filename):
    """从文件名提取品名"""
    # 去掉扩展名
    name = os.path.splitext(filename)[0]

    # 去掉 QS-xxxxx-xx 编号前缀
    name = re.sub(r'^QS-\d+-\d+\s*', '', name)

    # 去掉末尾的"标准质量标准" (先尝试匹配这个更长的)
    name = re.sub(r'标准质量标准$', '', name)
    # 去掉末尾的"质量标准"
    name = re.sub(r'质量标准$', '', name)

    # 去掉末尾的括号编号如 (1)
    name = re.sub(r'\(\d+\)$', '', name)

    # 去掉存货编码描述如（存货编码18010228）
    name = re.sub(r'（存货编码\d+）', '', name)

    # 去掉首尾空格
    name = name.strip()

    # 跳过空名
    if not name:
        return None

    return name

def get_category(filepath):
    """从文件路径推断品类"""
    # 取相对路径中倒数第二级目录
    parts = filepath.replace('\\', '/').split('/')
    for part in parts:
        for key, cat in CATEGORY_MAP.items():
            if key in part:
                return cat
    return '原料'

def import_products(qs_dir, db):
    # 收集所有质量标准 .doc / .docx 文件
    seen_names = {}  # name -> (category, code)
    total = 0

    for root, dirs, files in os.walk(qs_dir):
        for f in files:
            # 只处理质量标准文件，排除操作规程
            if '检验标准操作规程' in f:
                continue
            if not (f.endswith('.doc') or f.endswith('.docx')):
                continue
            if not ('质量标准' in f or '标准质量标准' in f):
                continue

            filepath = os.path.join(root, f)
            product_name = extract_product_name(f)
            if not product_name:
                print(f'  [跳过] 无法提取品名: {f}')
                continue

            # 从文件名提取物料编码（QS-后面的数字部分）
            code_match = re.search(r'QS-(\d+-\d+)', f)
            code = code_match.group(1) if code_match else None

            # 防止因"标准质量标准"被去掉后为空
            if not product_name.strip():
                continue

            category = get_category(filepath)

            if product_name in seen_names:
                # 如果已有同名但不同code，保留第一个
                continue

            seen_names[product_name] = {
                'name': product_name,
                'code': code,
                'category': category
            }
            total += 1

    # 导入数据库
    imported = 0
    skipped = 0
    for name, info in seen_names.items():
        existing = db.query(Product).filter(Product.name == name).first()
        if existing:
            skipped += 1
            continue

        product = Product(
            code=info['code'],
            name=name,
            category=info['category'],
            source='doc'
        )
        db.add(product)
        imported += 1

    db.commit()
    return total, imported, skipped

if __name__ == "__main__":
    qs_dir = r"G:\00software\48工作量计算\2-质量标准（QS）"
    if not os.path.exists(qs_dir):
        print(f"目录不存在: {qs_dir}")
        sys.exit(1)

    Base.metadata.create_all(bind=engine)
    db = SessionLocal()

    try:
        print("正在从文件名提取品名...")
        total, imported, skipped = import_products(qs_dir, db)
        print(f"\n完成!")
        print(f"  共发现 {total} 个文件")
        print(f"  导入 {imported} 个新品名")
        print(f"  跳过 {skipped} 个已存在")

        # 显示前20个导入的品名
        if imported > 0:
            samples = db.query(Product).order_by(Product.id.desc()).limit(20).all()
            print(f"\n最近导入的品名 (前20):")
            for p in samples:
                print(f"  [{p.category}] {p.name}")

        # 显示总数
        total_products = db.query(Product).count()
        print(f"\nproducts 表总记录数: {total_products}")

    finally:
        db.close()
