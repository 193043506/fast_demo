from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.dependencies import get_db
from app.common.response import Response
from app.schemas.category import CategoryCreateRequest, CategoryResponse
from app.services import category_service
from typing import Annotated
router = APIRouter(prefix="/categories", tags=["分类相关的接口"])




"""
@router.post((路径+返回格式声明)
客户端给的是一个json文本数据，框架解析成dict,然后pandic模型解析成CategoryCreateReq对象
看到 payload: CategoryCreateRequest → 把请求体 JSON 校验并转成这个模型传进来
看到 db: Session = Depends(get_db) → 调用 get_db() 拿到 Session 传进来

"""

    #装饰器在启动时登记了一条规则（"这个函数返回值要按 Response 格式处理"）；
    # 请求时框架调用函数、 return返回后、然后查这条规则把结果加工成Response格式，再加工成 JSON 发给客户端。
@router.post(
        "",
        response_model=Response, 
        summary="新增商品分类",
        description="接收分类名称，创建分类并返回分类信息；分类名称重复时返回409。",
        )
def create_category(payload: CategoryCreateRequest, db: Annotated[Session, Depends(get_db)]):

    #Response.success(data) = "把业务数据 data 装进 {code:200, message:'请求成功', data:...} 这个统一外壳，
    # 造一个 Response 对象返回"——它只是帮你自动填好成功场景的固定字段，让所有接口返回格式一致。
    return Response.success(
        #2.CategoryResponse.model_validate(ORM对象) = "按 CategoryResponse 的字段清单，
        # 从 ORM 对象上把 id/name/create_time 抄过来、校验类型、造一个干净的输出对象"——它是数据库数据变成对外 JSON 之前的必要中转站。
               data=CategoryResponse.model_validate(
                #1.嵌套先走最里层，返回的是orm对象
               category_service.create_category(db, payload)
            )
        )

@router.get(
    "",
    response_model=Response,
    summary="查询商品分类列表",
    description="按分类ID倒序返回所有分类；没有分类时，data为空列表。",
)
def read_categories(db: Annotated[Session, Depends(get_db)]):
    return Response.success(
        data=[
            CategoryResponse.model_validate(item)
            for item in category_service.get_categories(db)  # model
        ]  # [CategoryResponse1, CategoryResponse2, ...]
    )