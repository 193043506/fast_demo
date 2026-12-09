import logging

from sqlalchemy import select
from sqlalchemy.exc import IntegrityError, SQLAlchemyError
from sqlalchemy.orm import Session

from app.common.exceptions import BusinessError
from app.models import Category
from app.schemas.category import CategoryCreateRequest

logger = logging.getLogger(__name__)

# 请求1：查询 “饮料” -> 饮料没有 -> 写进去 新增 "饮料"
# 请求2：查询 “饮料” -> 饮料没有 —> 新增 "饮料"（报错了）

#payload: CategoryCreateRequest,经过框架校验过后的数据
def create_category(db: Session, payload: CategoryCreateRequest) -> Category:
    name = payload.name.strip()
    # 去掉首尾空白后不能没有内容，避免保存看不见名称的分类。
    if not name:
        raise BusinessError("分类名称不能只包含空白")

    # statement = select(Category.id).where(Category.name == name)
    # exsist_id = db.scalar(statement)
    # if exsist_id is not None:
    #     raise BusinessError("分类名称已存在", code=409)



    #这就是实例化一个 ORM 对象：(orm对象待写入就是数据库的一行)
    category = Category(name=name)
    #往数据库里传 
    try:
        db.add(category)
        db.commit()

        #提交的只有name，里面的id和create_time都是数据库自增和自己创建的时间
        # refresh 刷新：按主键重新从数据库读一遍，把生成的 id、create_time 填回对象category
        db.refresh(category)
    except SQLAlchemyError as exc:
        db.rollback()
        logger.exception("新增分类数据库操作失败")
        # 分类名有唯一约束，仅 MySQL 1062 表示这里的重名冲突。
        if isinstance(exc, IntegrityError) and exc.orig.args[0] == 1062:
            raise BusinessError("分类名称已存在", code=409) from exc
        raise
    #此时返回的ORM对象有name,id,create_time
    return category


def get_categories(db: Session):
    """查询所有的商品分类"""
    try:
        #order_by(Category.id.desc()) 指定按 ID 从大到小排列
        #select(Category) 构造查询分类的语句，此时还没有执行 SQL
        statement = select(Category).order_by(Category.id.desc())
        """
        db.scalars(statement) 执行语句并取得其中的 ORM 对象，.all() 将全部对象取出。
        直接使用 db.execute(statement).all() 得到的是包含对象的行，
        而这里需要分类对象列表，所以使用 scalars()。没有记录时返回空列表。
        """

        # 返回分类 ORM 对象列表，还不是 JSON 响应。
        return db.scalars(statement).all()
    except SQLAlchemyError as exc:
        logger.exception("查询分类列表失败")
        raise BusinessError("查询分类失败，请稍后重试", code=500) from exc