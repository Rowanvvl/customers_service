import asyncio
import json
from abc import abstractmethod, ABC
from dataclasses import dataclass

from config.config import settings
from domain.message import UserMessage
from domain.state import DialogueState
from utils import httpx_client

@dataclass
class KnowledgeChunk:
    content: str=""

class KnowledgeProvider(ABC):
    provider_id: str = ""
    @abstractmethod
    async def execute(self,state:DialogueState,user_message:UserMessage)->list[KnowledgeChunk]:
        pass

class ApiProductProvider(KnowledgeProvider):
    provider_id = "api.product"

    async def execute(self,state:DialogueState,user_message:UserMessage)->list[KnowledgeChunk]:
        product_id = state.shared.focused_object.id
        url = f"{settings.commerce_api_base_url}/products/{product_id}"
        response = await httpx_client.http_client.get(url)
        data = response.json().get("data",{})
        chunk = json.dumps(data,ensure_ascii=False)
        return [KnowledgeChunk(content=chunk)]

class ApiOrderProvider(KnowledgeProvider):
    provider_id = "api.order"

    async def execute(self, state: DialogueState,
                      user_message: UserMessage) -> list[KnowledgeChunk]:
        order_id = state.shared.focused_object.id

        order_url = f"{settings.commerce_api_base_url}/orders/{order_id}"

        logis_url = f"{settings.commerce_api_base_url}/orders/{order_id}/logistics"

        order_info,logis_info = await asyncio.gather(
            httpx_client.http_client.get(order_url),
            httpx_client.http_client.get(logis_url)
        )
        # list[KnowledgeChunk]
        chunk = json.dumps({
            "order_detail": order_info.json().get("data", {}),
            "logis_detail": logis_info.json().get("data", {}),
            }, ensure_ascii=False
        )
        return [KnowledgeChunk(content=chunk)]

class FAQProvider(KnowledgeProvider):
    provider_id = "faq.default"
    async def execute(self, state: DialogueState,user_message:UserMessage)->list[KnowledgeChunk]:
        return [KnowledgeChunk(content="未检索到相关问题")]

class RAGProvider(KnowledgeProvider):
    provider_id = "rag.default"
    async def execute(self, state: DialogueState,user_message:UserMessage)->list[KnowledgeChunk]:
        return [KnowledgeChunk(content="未检索到相关问题")]