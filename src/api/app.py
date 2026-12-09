"""
    创建fastapi对象
"""
from fastapi import FastAPI

from api.chat_router import chat_router

# @asynccontextmanager
# async def lifespan(app: FastAPI):
#     init_db_engine()
#     yield
#     await close_db_engine()
#
# app = FastAPI(lifespan=lifespan)
app = FastAPI()
app.include_router(chat_router)