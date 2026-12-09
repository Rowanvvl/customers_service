from domain.state import DialogueState
from task.action.base import ActionResult, Action
from task.action.registry import ActionRegistry


class ActionRunner:
    def __init__(self,action_registry:ActionRegistry):
        self.action_registry:ActionRegistry = action_registry

    async def execute(self,action_name:str,state:DialogueState)->ActionResult:
        action:Action = self.action_registry.get(action_name)
        result:ActionResult = await action.run(state=state)
        return result