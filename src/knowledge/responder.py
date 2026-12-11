from langchain_core.output_parsers import StrOutputParser
from langchain_core.prompts import PromptTemplate

from domain.message import BotMessage, UserMessage
from domain.state import DialogueState
from knowledge.provider import KnowledgeChunk
from prompts.history_builder import HistoryBuilder
from prompts.loader import load_prompt
from utils.llm import llm


class KnowledgeResponder:
    async def respond(self, state:DialogueState,user_message:UserMessage,
                      chunks:list[KnowledgeChunk])->BotMessage:
        text = load_prompt("knowledge_respond")
        prompt = PromptTemplate.from_template(
            text,template_format="jinja2"
        )

        chain = prompt |llm |StrOutputParser()

        result = await chain.ainvoke(
            input={
                "user_message":HistoryBuilder.render_user_message(user_message),
                "history":HistoryBuilder.build(
                    state.shared.sessions[-1].turns
                ),
                "knowledge_content":'\n'.join([
                    chunk.content
                    for chunk in chunks
                ])
            }
        )

        return BotMessage(text=result)