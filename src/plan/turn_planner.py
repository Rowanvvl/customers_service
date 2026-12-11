import json
from dataclasses import asdict

from langchain_core.output_parsers import JsonOutputParser
from langchain_core.prompts import PromptTemplate

from domain.message import UserMessage
from domain.state import DialogueState, Turn
from knowledge.intents import KNOWLEDGE_INTENTS
from prompts.history_builder import HistoryBuilder
from prompts.loader import load_prompt
from prompts.models import TurnPlan
from task import flow
from task.flow.models import FlowCatalog
from utils.llm import llm


class TurnPlanner:

    async def plan(self,state:DialogueState,user_message:UserMessage,flow_catalog:FlowCatalog)->TurnPlan:

        prompt_text = load_prompt("turn_plan")
        prompt = PromptTemplate.from_template(prompt_text,template_format="jinja2",)

        chain = prompt | llm | JsonOutputParser()

        user_message = HistoryBuilder.render_user_message(user_message)

        turns:list[Turn] = state.shared.sessions[-1].turns
        conversation_history = HistoryBuilder.build(turns)

        focused_object_json = json.dumps(
            asdict(state.shared.focused_object)
             if state.shared.focused_object else None,
        )

        task_state_json = json.dumps(
            asdict(state.tasks)
            if state.tasks else None,
        )

        flows_json = [
            {
                k:v for k,v in asdict(flow).items()
                if k !="steps"
            }
            for flow in flow_catalog.flows.values()
        ]

        knowledge_intents_json = json.dumps(
            [
                {
                    "id":intent.id,
                    "description":intent.description,
                }
                for intent in KNOWLEDGE_INTENTS.values()
            ],ensure_ascii=False
        )


        result = await chain.ainvoke(
            {
                "flows_json": flows_json,
                "knowledge_intents_json": knowledge_intents_json,  # todo 后续完成
                "task_state_json": task_state_json,
                "focused_object_json": focused_object_json,
                "conversation_history": conversation_history,
                "user_message": user_message,
            }
        )

        return TurnPlan.from_dict(result)