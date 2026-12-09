from fastapi import Depends
from sqlalchemy.ext.asyncio import AsyncSession

from engine.builder import build_engine
from engine.dialogue_engine import DialogueEngine
from repository.dialogue_repository import DialogueRepository
from service.dialogue_service import DialogueService
from utils import db


async def get_session():
    async with db.async_session() as session:
        yield session

# 创建repository对象方法
async def get_repository(session: AsyncSession = Depends(get_session)):
    return DialogueRepository(
        session=session,
    )

def init_dialogue_engine():
    global _dialogue_engine
    _dialogue_engine = build_engine()
# 创建engine对象方法
async def get_engine():
    return _dialogue_engine

# 返回DialogueService对象
async def get_dialogue_service(
        dialogue_repository: DialogueRepository=Depends(get_repository),
        dialogue_engine: DialogueEngine=Depends(get_engine)):
    return DialogueService(
        dialogue_repository=dialogue_repository,
        dialogue_engine=dialogue_engine
    )
