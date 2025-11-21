from fastapi import APIRouter
from app.api.routes import auth, diagnosis, image_diagnosis

api_router = APIRouter()
api_router.include_router(auth.router, prefix="/auth", tags=["auth"])
api_router.include_router(diagnosis.router, prefix="/diagnosis", tags=["diagnosis"])
api_router.include_router(image_diagnosis.router, prefix="/image", tags=["image-diagnosis"])
