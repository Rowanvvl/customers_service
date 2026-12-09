"""
    启动服务模块
"""
import uvicorn

from api.dependence import init_dialogue_engine
from config.config import settings
from utils.db import init_db_engine
from utils.httpx_client import init_http_client

if __name__ == '__main__':
    init_db_engine()
    init_dialogue_engine()
    init_http_client()
    uvicorn.run('api.app:app', host=settings.app_host, port=settings.app_port)
