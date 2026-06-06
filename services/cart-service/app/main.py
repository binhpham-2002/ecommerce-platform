from fastapi import FastAPI

from app.api.routes import router
from app.database.session import engine
from app.models.cart import Base

Base.metadata.create_all(bind=engine)

app = FastAPI(title="Cart Service")
app.include_router(router)
