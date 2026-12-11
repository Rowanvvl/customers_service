import time
import uuid
from dataclasses import asdict
from pathlib import Path

from chitchat.chitchat_handler import ChitChatHandler
from clarify.clarify_responder import ClarifyResponder
from domain.message import UserMessage, ProcessResult, MessageType, BotMessage
from domain.state import DialogueState, Session, Turn, FocusedObject
from knowledge.knowledge_handler import KnowledgeHandler
from plan.turn_planner import TurnPlanner
from plan.validator import TurnPlanValidator
from prompts.command import SetSlotsCommand
from prompts.models import TurnPlan, TurnPlanValidationResult, ClarifyReason
from task.flow.load_yaml import FlowLoader
from task.flow.models import FlowCatalog, Flow
from task.flow.steps import FlowStep, CollectSlotStep
from task.task_handler import TaskHandler


class DialogueEngine:

    def __init__(self,turn_planner:TurnPlanner,
                 turn_plan_validator:TurnPlanValidator,
                 task_handler:TaskHandler,
                 chit_chat:ChitChatHandler,
                 clarify_responder:ClarifyResponder,
                 know_handler:KnowledgeHandler):
        self.turn_planner = turn_planner
        self.turn_plan_validator = turn_plan_validator
        self.task_handler = task_handler
        self.chit_chat = chit_chat
        self.clarify_responder = clarify_responder
        self.know_handler = know_handler

    async def process_message(self, state: DialogueState, user_message: UserMessage) -> ProcessResult:
        self._prepare_current_session(state)







        if user_message.type == MessageType.TEXT:
            messages:list[BotMessage] = await self._execute_text_message(user_message,state)
        else:
            messages:list[BotMessage] = await self._execute_object_message(user_message,state)

        turn = Turn(
            turn_id=str(uuid.uuid4()),
            user_message=user_message,
            bot_message=messages,
        )

        state.shared.sessions[-1].turns.append(turn)

        return ProcessResult(
            sender_id=user_message.sender_id,
            message_id=user_message.message_id,
            messages=messages,
        )




    def _prepare_current_session(self, state: DialogueState):
        if not state.shared.sessions:
            state.shared.create_new_session()

        else:
            session = state.shared.sessions[-1]

            now = time.time()
            if now - session.last_activity_at > 60*60:
                state.clear_current_task()
                state.shared.create_new_session()

            else:
                session.last_activity_at = now

    async def _execute_object_message(self, user_message:UserMessage, state:DialogueState)->list[BotMessage]:
        state.shared.focused_object=FocusedObject(
            **asdict(user_message.object),
        )
        is_can:bool = self._is_can_slot_data(state)
        if is_can:
            if user_message.object.type == "order":
                slots={"order_number":user_message.object.id}
            else:
                slots={"product_id":user_message.object.id}

            command = SetSlotsCommand(
                command="set_slots", slots=slots
            )
            return await self.task_handler.execute(
                commands=[command],
                state=state,
                user_message=user_message,
            )
        else:
            return await self.clarify_responder.respond(
                reason=ClarifyReason.OBJECT_REQUIRES_INTENT,
                state=state,
                user_message=user_message,
            )



    async def _execute_text_message(self, user_message, state)->list[BotMessage]:
        flow_loader = FlowLoader()
        path = Path(__file__).parents[2]/"flow_config"/"user_flows.yml"
        flow_catalog:FlowCatalog = flow_loader.load(path)

        turn_plan:TurnPlan = await self.turn_planner.plan(
            state=state,
            flow_catalog=flow_catalog,
            user_message=user_message
        )
        # 2 对意图识别结果进行校验
        validation:TurnPlanValidationResult = (
            self.turn_plan_validator.validate(
                turn_plan=turn_plan,
                state=state,
                flow_catalog=flow_catalog
            ))

        # 3 如果校验失败，执行澄清回复
        if not validation.valid:
            return await self.clarify_responder.respond(
                reason=validation.reason,
                state=state,
                user_message=user_message,
            )

        # 4 如果校验成功，根据意图识别方向，调用不同处理器
        ## 任务流程方向
        if turn_plan.task:
            messages:list[BotMessage] = await self.task_handler.execute(
                commands=turn_plan.task.commands,
                state=state,
                user_message=user_message,
            )
            return messages

        ## 信息检索方向
        if turn_plan.knowledge:
            return await self.know_handler.handler(
                knowledge_intents=turn_plan.knowledge.intents,
                state=state,
                user_message=user_message,
            )

        ## 闲聊方向
        if turn_plan.chitchat:
            return await self.chit_chat.chitchat(
                state=state,
                user_message=user_message
            )

    def _is_can_slot_data(self, state:DialogueState)->bool:
        active_task = state.tasks.active
        if not active_task:
            return False
        step_id = active_task.step_id
        flow_loader = FlowLoader()
        path = Path(__file__).parents[2]/"flow_config"/"user_flows.yml"
        flow_catalog:FlowCatalog = flow_loader.load(path)
        flow:Flow = flow_catalog.get_flow_by_flow_id(
            state.tasks.active.flow_id
        )
        flow_step:FlowStep = flow.get_step_by_step_id(step_id)
        if not isinstance(flow_step, CollectSlotStep):
            return False
        slot_name = flow_step.slot_name
        object_type = state.shared.focused_object.type
        if slot_name == "order_number" and object_type == "order":
            return True
        if slot_name == "product_id" and object_type == "product":
            return True
        return False












