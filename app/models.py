from decimal import Decimal
from sqlalchemy import Boolean, ForeignKey, Numeric, String
from sqlalchemy.orm import Mapped, mapped_column
from app.database import Base
#分类表
class Category(Base):
    __tablename__ = "categories"
    __table_args__ = {"comment":"商品分类表"}

    name: Mapped[str] = mapped_column(
        String(50), nullable=False, unique=True, comment="分类名称"
    )

#商品表
class Product(Base):
    __tablename__ = "products"
    __table_args__ = {"comment": "商品表"}
    category_id: Mapped[int] = mapped_column(
        ForeignKey("categories.id"), nullable=False, comment="所属分类ID"
        )
    name: Mapped[str] = mapped_column(
                String(50), nullable= False, comment="商品名称"
    )
    #Numeric(8, 2) 在 MySQL 中生成 DECIMAL(8, 2)：总共最多 8 位数字，其中 2 位为小数
    price: Mapped[Decimal] = mapped_column(
        Numeric(8, 2), nullable=False, comment="商品单价（元）"
    )
    stock: Mapped[int] = mapped_column(
        nullable=False, default=0, comment="库存数量"
    )
    shelf_status: Mapped[bool] = mapped_column(
        Boolean, nullable=False, default=True, comment="是否上架"
    )
    