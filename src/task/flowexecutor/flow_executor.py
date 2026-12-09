
from domain.message import UserMessage, BotMessage
from domain.state import DialogueState
from task.action.base import ActionResult
from task.action.runner import ActionRunner
from task.flow.links import FlowStepLink, ConditionalLink
from task.flow.models import FlowCatalog, Flow
from task.flow.steps import FlowStep, StartFlowStep, ResponseFlowStep, CollectSlotStep, ActionFlowStep, EndFlowStep
from task.response.response_render import ResponseRender


class FlowExecutor:

    def __init__(self,response_render:ResponseRender,action_runner:ActionRunner):
        self.response_render = response_render
        self.action_runner = action_runner

    async def ececutor(self,state:DialogueState,user_message:UserMessage,flow_catalog:FlowCatalog)->list[BotMessage]:
        bot_messages:list[BotMessage]=[]

        if not state.tasks.active:
            return bot_messages

        for _ in range(100):
            step_id = state.tasks.active.step_id
            flow:Flow = flow_catalog.get_flow_by_flow_id(state.tasks.active.flow_id)
            flow_step:FlowStep = flow.get_step_by_step_id(step_id)

            if isinstance(flow_step,StartFlowStep):
                self._run_next_step(flow_step,state)
                continue
            if isinstance(flow_step, ResponseFlowStep):
                bot_message:BotMessage = await self.response_render.render(
                    template=flow_step.template,
                    state=state,
                    user_message=user_message
                )
                bot_messages.append(bot_message)
                self._run_next_step(flow_step,state)
                continue
            # collect步骤
            if isinstance(flow_step,CollectSlotStep):
                is_has:bool= await  self._get_slots_data(
                    step=flow_step,
                    state=state,
                    user_message=user_message,
                    bot_messages=bot_messages
                )
                if is_has:
                    self._run_next_step(flow_step,state)
                    continue
                else:
                    return bot_messages

            # action步骤
            if isinstance(flow_step,ActionFlowStep):
                action_name = flow_step.action
                action_result:ActionResult = await self.action_runner.execute(
                    action_name=action_name,
                    state=state,
                )

                state.tasks.active.slots.update(
                    action_result.slot_update
                )
                self._run_next_step(flow_step,state)
                continue

            # end步骤
            if isinstance(flow_step,EndFlowStep):
                state.tasks.active=None
                return bot_messages

    def _run_next_step(self, flow_step:FlowStep, state:DialogueState):
        next_step_id = self._get_next_value(flow_step.next,state)
        state.tasks.active.step_id = next_step_id
    def _get_next_value(self, next:list[FlowStepLink], state:DialogueState)->str:
        if len(next)==1:
            return next[0].target
        for link in next:
            if isinstance(link, ConditionalLink):
                result = bool(eval(link.condition,{},{"slots":state.tasks.active.slots}))
                if result:
                    return link.target

        raise Exception("No next step")

    async def _get_slots_data(self,step:CollectSlotStep,state:DialogueState,user_message:UserMessage,bot_messages:list[BotMessage])->bool:
        slots:dict=state.tasks.active.slots
        slot_name=step.slot_name
        slot_value=slots.get(slot_name)
        if not slot_value:
            self._get_slot_data_from_object_message(step,state)
        slot_value=state.tasks.active.slots.get(step.slot_name)
        if not slot_value:
            bot_message:BotMessage = await self.response_render.render(
                template=step.template,
                state=state,
                user_message=user_message
            )
            bot_messages.append(bot_message)
            return False
        else:
            return True

    def _get_slot_data_from_object_message(self, step, state):
        if not state.shared.focused_object:
            return
        if (step.slot_name=="order_number" and state.shared.focused_object.type=="order"):
            state.tasks.active.slots.update(
                {step.slot_name:state.shared.focused_object.id}
            )
            return
        if (step.slot_name=="product_id" and state.shared.focused_object.type=="product"):
            state.tasks.active.slots.update(
                {step.slot_name:state.shared.focused_object.id}
            )
            return
