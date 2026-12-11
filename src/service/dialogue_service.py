from domain.message import ProcessResult
from domain.state import DialogueState
from engine.dialogue_engine import DialogueEngine
from repository.dialogue_repository import DialogueRepository


class DialogueService:
    def __init__(self,
                 dialogue_repository:DialogueRepository,
                 dialogue_engine:DialogueEngine):
        self.dialogue_repository = dialogue_repository
        self.dialogue_engine = dialogue_engine

    async def process_message(self,user_message):
        sender_id = user_message.sender_id
        state:DialogueState = await self.dialogue_repository.load_state(sender_id)

        process_result:ProcessResult = await self.dialogue_engine.process_message(state = state,user_message = user_message)

        await  self.dialogue_repository.save_state(state)

        return process_result

    async def get_history_data(self, sender_id)->DialogueState:
        return await self.dialogue_repository.load_state(sender_id)