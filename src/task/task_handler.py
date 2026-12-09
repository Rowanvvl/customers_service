from pathlib import Path

from domain import state
from domain.message import UserMessage, BotMessage
from domain.state import DialogueState
from prompts.command import Command
from task.command.command_process import CommandProcessor
from task.command.task_event import TaskEvent
from task.flow.load_yaml import FlowLoader
from task.flow.models import FlowCatalog
from task.flowexecutor.flow_executor import FlowExecutor
from task.tasklifcycle.tasklifecycle import TaskLifecycleResponder


class TaskHandler:
    def __init__(self,command_processor:CommandProcessor,task_lifecycle:TaskLifecycleResponder,flow_executor:FlowExecutor):
        self.command_processor = command_processor
        self.task_lifecycle = task_lifecycle
        self.flow_executor = flow_executor

    async def execute(self,commands:list[Command],state:DialogueState,user_message:UserMessage):
        flow_loader = FlowLoader()
        path = Path(__file__).parents[2]/ 'flow_config' / 'user_flows.yml'
        flow_catalog:FlowCatalog = flow_loader.load(path)

        events:list[TaskEvent] = await self.command_processor.process(
        commands=commands,
        state=state,
        flow_catalog=flow_catalog
        )

        messages:list[BotMessage] = await self.task_lifecycle.responder(
        events=events,
        flow_catalog=flow_catalog
        )

        bot_messages:list[BotMessage] = await self.flow_executor.ececutor(
            state=state,
            user_message=user_message,
            flow_catalog=flow_catalog
        )
        messages.extend(bot_messages)

        return messages