from pydantic import TypeAdapter
from sqlalchemy import select
from sqlalchemy.dialects.mysql import insert
from sqlalchemy.ext.asyncio import AsyncSession

from domain.state import DialogueState
from repository.orm.dialogue_state import DialogueStateRecord

type_adapter = TypeAdapter(DialogueState)

class DialogueRepository:
    def __init__(self,session:AsyncSession):
        self.session = session

    async def load_state(self,sender_id:str)->DialogueState:
        sql = (select(DialogueStateRecord).where(DialogueStateRecord.sender_id == sender_id))

        result = await self.session.execute(sql)
        record = result.scalar_one_or_none()

        if record:
            state = type_adapter.validate_json(record.state_json)
            return state
        else:
            return DialogueState(
                sender_id = sender_id,
            )

    async def save_state(self,state:DialogueState):

        state_json = type_adapter.dump_json(state).decode("utf-8")

        sql = insert(DialogueStateRecord).values(
            sender_id = state.sender_id,
            state_json = state_json
        )

        on_key_update = sql.on_duplicate_key_update(
            state_json=state_json
        )

        await self.session.execute(on_key_update)
        await self.session.commit()


