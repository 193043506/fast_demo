from fastapi import APIRouter

from app.api.categories import router as category_router

router = APIRouter(prefix="/api")
router.include_router(category_router)