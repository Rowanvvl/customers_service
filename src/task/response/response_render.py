from jinja2 import Template
from langchain_core.output_parsers import StrOutputParser
from langchain_core.prompts import PromptTemplate

from domain.message import UserMessage, BotMessage
from domain.state import DialogueState
from prompts.history_builder import HistoryBuilder
from task.flow.response import ResponseTemplate, ResponseMode
from utils.llm import llm


class ResponseRender:

    async def render(self,template:ResponseTemplate,
                     state:DialogueState,
                     user_message:UserMessage)->BotMessage:

        if template.mode == ResponseMode.STATIC:
            template_text = Template(template.text)
            render_text = template_text.render(slots=state.tasks.active.slots)
            return BotMessage(text=render_text)

        if template.mode == ResponseMode.REPHRASE:
            template_text = Template(template.text)
            render_text = template_text.render(slots=state.tasks.active.slots)
            prompt = PromptTemplate.from_template(
                template.prompt,template_format="jinja2",
            )
            chain = prompt | llm | StrOutputParser()
            result = await chain.ainvoke(
                {
                    "history":HistoryBuilder.build(state.shared.sessions[-1].turns),
                    "user_message":HistoryBuilder.render_user_message(user_message),
                    "current_response":render_text,
                }
            )
            return BotMessage(text=result)

        if template.mode == ResponseMode.GENERATE:
            prompt = PromptTemplate.from_template(
                template.prompt,template_format="jinja2",
            )
            chain = prompt | llm | StrOutputParser()
            result = await chain.ainvoke(
                {
                    "history":HistoryBuilder.build(state.shared.sessions[-1].turns),
                    "user_message": HistoryBuilder.render_user_message(user_message),
                    "current_response": {},
                }
            )
            return BotMessage(text=result)
        raise Exception(f"Unknown mode: {template.mode}")