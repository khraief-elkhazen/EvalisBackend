from fastapi import FastAPI
from login import router as login_router
from admin_routes import router as users_router
from tutor_routes import router as tutor_router
app = FastAPI()
app.include_router(login_router)
app.include_router(users_router)
app.include_router(tutor_router)