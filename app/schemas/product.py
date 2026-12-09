from datetime import datetime
from decimal import Decimal

from pydantic import BaseModel, ConfigDict, Field, field_serializer


class ProductCreateRequest(BaseModel):
    category_id: int = Field(gt=0, description="所属分类ID")
    name: str = Field(min_length=1, max_length=50, description="商品名称")
    price: Decimal = Field(
        ge=0, decimal_places=2, max_digits=8, description="商品单价（元）"
    )
    stock: int = Field(default=0, ge=0, description="库存数量")
    shelf_status: bool = Field(default=True, description="是否上架")


class ProductResponse(BaseModel):
    """
    from_attributes=True 是个开关，让 Pydantic 能"从对象的属性（obj.name）里读值"，
    而不是只能从字典的键（dict['name']）里读——因为你要传给它的是 ORM 对象，不开这个开关就报错。
    """
    model_config = ConfigDict(from_attributes=True)

    id: int = Field(description="商品ID")
    category_id: int = Field(description="所属分类ID")
    name: str = Field(description="商品名称")
    price: Decimal = Field(description="商品单价（元）")
    stock: int = Field(description="库存数量")
    shelf_status: bool = Field(description="是否上架")
    create_time: datetime = Field(description="创建时间")

    """给 price 和 create_time 两个字段各挂了个格式化函数——框架输出 JSON 时自动调用，
    把价格变成"3.50"这样两位小数的字符串、把时间变成"2026-12-06 20:30:00"这样的文本
    """


    @field_serializer("price")
    def serialize_price(self, value: Decimal) -> str:
        return f"{value:.2f}"

    @field_serializer("create_time")
    def serialize_create_time(self, value: datetime) -> str:
        return value.strftime("%Y-%m-%d %H:%M:%S")

"""
为什么单独建一个类？因为返回只有个数字，用不着 7 个字段的 ProductResponse。​不同接口返回不同形状，就各建各的 Response
"""
class ProductCountResponse(BaseModel):
    total: int = Field(description="全部商品数量")



#class ProductPageResponse 是给"分页查询列表"的接口用，表明数据出来的时候的格式是按照items,total,page,page_size返回的
class ProductPageResponse(BaseModel):
    #list[ProductResponse]  是类型注解
    items: list[ProductResponse] = Field(description="当前页商品")
    total: int = Field(description="符合条件的商品总数")
    page: int = Field(description="当前页码")
    page_size: int = Field(description="每页条数")