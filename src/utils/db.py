"""
    操作mysql数据库
"""
import asyncio

from sqlalchemy.ext.asyncio import AsyncEngine, async_sessionmaker, AsyncSession, create_async_engine
from sqlalchemy import text

from config.config import settings

engine: AsyncEngine | None = None

async_session: async_sessionmaker[AsyncSession]

def init_db_engine():
    global engine, async_session
    # 创建engine对象
    engine = create_async_engine(
        settings.database_url,
        echo=True,# 测试输出底层语句
    )
    # 基于engine创建session对象
    async_session = async_sessionmaker(engine)

# 关闭资源方法
async def close_db_engine():
    await engine.dispose()

async def test():
    init_db_engine()
    async with async_session() as session:
        result = await session.execute(text("select 1"))
        print(result.fetchone())
    await close_db_engine()

if __name__ == '__main__':
    asyncio.run(test())