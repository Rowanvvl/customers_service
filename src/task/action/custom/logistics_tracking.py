from config.config import settings
from domain.state import DialogueState
from task.action.base import Action, ActionResult
from utils import httpx_client


class LogisticsAction(Action):
    name = 'action_lookup_logistics'

    async def run(self,state:DialogueState)->ActionResult:

        order_number = state.tasks.active.slots.get("order_number")
        url = f"{settings.commerce_api_base_url}/orders/{order_number}/logistics"
        response = await httpx_client.http_client.get(url)
        data = response.json().get("data",{})
        return ActionResult(
            slot_update={
                "logistics_company":data.get("logistics_company","未知"),
                "tracking_number":data.get("tracking_number","未知"),
                "logistics_status": data.get("status","未知"),
            }
        )