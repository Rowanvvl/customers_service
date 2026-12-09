
from domain.message import BotMessage
from task.command.task_event import TaskEvent, TaskStarted, TaskSwitched, TaskResumed, TaskCanceled
from task.flow.models import FlowCatalog, Flow


class TaskLifecycleResponder:

    async def responder(self, events:list[TaskEvent],flow_catalog:FlowCatalog):
        messages:list[BotMessage] = []
        for event in events:
            bot_message:BotMessage = self._execute_event(event, flow_catalog)
            messages.append(bot_message)
        return messages

    def _get_flow_name(self,flow_id:str,flow_catalog:FlowCatalog):
        flow:Flow = flow_catalog.get_flow_by_flow_id(flow_id)
        return flow.name

    def _execute_event(self, event:TaskEvent, flow_catalog:FlowCatalog)->BotMessage:
        if isinstance(event,TaskStarted):
            flow_id = event.task.flow_id
            flow_name = self._get_flow_name(flow_id,flow_catalog)
            return BotMessage(text=f"现在开始执行{flow_name}")

        if isinstance(event,TaskSwitched):
            previous = self._get_flow_name(event.previous.flow_id,flow_catalog)
            current = self._get_flow_name(event.current.flow_id,flow_catalog)
            return BotMessage(text=f"现在把{previous}暂停，开始{current}")

        if isinstance(event,TaskResumed):
            flow_name = self._get_flow_name(event.task.flow_id,flow_catalog)
            return BotMessage(text=f"继续{flow_name}")

        if isinstance(event,TaskCanceled):
            flow_name = self._get_flow_name(event.task.flow_id,flow_catalog)
            return BotMessage(text=f"好的现在把{flow_name}取消")

        return BotMessage(
            text="兜底"
        )

