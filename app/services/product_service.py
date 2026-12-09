import logging

from sqlalchemy.exc import SQLAlchemyError
from sqlalchemy.orm import Session

from app.common.exceptions import BusinessError
from app.models import Category, Product
from app.schemas.product import ProductCreateRequest


from sqlalchemy import func, select
logger = logging.getLogger(__name__)


def create_product(db: Session, payload: ProductCreateRequest) -> Product:
    name = payload.name.strip()
    # 先去掉首尾空白，再拒绝没有实际内容的商品名称。
    if not name:
        raise BusinessError("商品名称不能只包含空白")

    try:
        category = db.get(Category, payload.category_id)
        # 正整数分类 ID 仍可能不存在，确认分类后才允许新增商品。
        if category is None:
            raise BusinessError("商品分类不存在")

        # **{"name": "可口可乐"} -> name="可口可乐", stock=100
        product = Product(**payload.model_dump())
        product.name = name
        db.add(product)
        db.commit()
        db.refresh(product)
    except SQLAlchemyError:
        db.rollback()
        logger.exception("新增商品数据库操作失败")
        raise

    return product

#带搜索/筛选/分页取一批"的列表查询
def get_products(
    db: Session,
    keyword: str | None = None,
    category_id: int | None = None,
    page: int = 1,
    page_size: int = 10,
):
    #左边是真值就用左边，左边是假值（空）就用右边，如果客户端不传keyword就是None,None.strip()是错误用法
    keyword = (keyword or "").strip()
    filters = []
    # 有实际关键词时才搜索名称，未提供或只输入空白时不增加名称条件。
    if keyword:
        """
        contains 模糊查询
        Product.name.contains(keyword, autoescape=True) 表示商品名称包含关键词。
        它生成带参数的 LIKE 查询，autoescape=True 将关键词里的 %、_ 等字符按普通字符处理，输入 % 不会因此变成匹配全部名称。
        """
        filters.append(Product.name.contains(keyword, autoescape=True))  # %
    # 只有提供分类 ID 时才筛选，不把未提供分类误解为查询某个默认分类。
    if category_id is not None:
        filters.append(Product.category_id == category_id)

    try:
        total_statement = select(func.count(Product.id)).where(*filters)
        total = db.scalar(total_statement)  # 30

        """
        offset() 指定跳过多少条，limit() 指定最多取多少条：
        第1页跳过0条，第2页跳过 page_size 条，所以偏移量为 (page - 1) * page_size。
        这些步骤在数据库中执行，不是先取出全部记录再用 Python 切片。
        """
        statement = (
            select(Product)
            .where(*filters)
            .order_by(Product.id.desc())
            .offset(
                (page - 1) * page_size
            )  # page=1， page_size=10  第二页就从序号10开始查询   序号是从0开始计数的
            .limit(page_size)
        )
        items = db.scalars(statement).all()
        return {
            "items": items,
            "total": total,
            "page": page,
            "page_size": page_size,
        }
    except SQLAlchemyError as exc:
        logger.exception("查询商品列表失败")
        raise BusinessError("查询商品失败，请稍后重试", code=500) from exc

#查询全部商品数量,返回的是一个int
def count_products(db: Session):
    try:
        statement = select(func.count(Product.id))
        return db.scalar(statement)
    except SQLAlchemyError as exc:
        logger.exception("统计商品数量失败")
        raise BusinessError("统计商品失败，请稍后重试", code=500) from exc

#按 id 取一条"的详情查询
def get_product(db: Session, product_id: int):
    try:
        return db.get(Product, product_id)
    except SQLAlchemyError as exc:
        logger.exception("查询商品详情失败")
        raise BusinessError("查询商品失败，请稍后重试", code=500) from exc