from domain.message import UserMessage, BotMessage
from domain.state import DialogueState
from knowledge.intents import KNOWLEDGE_INTENTS
from knowledge.provider import KnowledgeChunk, KnowledgeProvider
from knowledge.registry import KnowledgeRegistry
from knowledge.responder import KnowledgeResponder


class KnowledgeHandler:
    def __init__(self,registry:KnowledgeRegistry,responder:KnowledgeResponder):
        self.registry = registry
        self.responder = responder

    async def handler(self,knowledge_intents:list[str],state:DialogueState,user_message:UserMessage)->list[BotMessage]:
        provider_ids:list[str] = self.get_provider_ids(knowledge_intents)
        final_result:list[KnowledgeChunk] = []
        for provider in provider_ids:
            provider_obj:KnowledgeProvider=(
                self.registry.get_provider_by_id(provider)
            )
            result:list[KnowledgeChunk]=await provider_obj.execute(
                state=state,
                user_message=user_message,
            )
            final_result.extend(result)

        bot_message:BotMessage=await self.responder.respond(
            chunks=final_result,
            state=state,
            user_message=user_message,
        )
        return [bot_message]

    def get_provider_ids(self, knowledge_intents:list[str]) -> list[str]:
        final_provider_ids:list[str]=[]
        for intent in knowledge_intents:
            final_provider_ids.extend(KNOWLEDGE_INTENTS[intent].provider_ids)
        return list(set(final_provider_ids))
