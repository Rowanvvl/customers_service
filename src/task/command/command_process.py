import uuid

from domain.state import DialogueState, TaskInstance
from prompts.command import Command, StartFlowCommand, ResumeTaskCommand, CancelTaskCommand, SetSlotsCommand
from task.command.task_event import TaskEvent
from task.flow.models import FlowCatalog, Flow
from task.flow.steps import FlowStep


class CommandProcessor:
    async def process(self,
                      commands:list[Command],
                      state:DialogueState,
                      flow_catalog:FlowCatalog)->list[TaskEvent]:
        events:list[TaskEvent] = []
        for command in commands:
            event: TaskEvent = self._execute_command(command, state, flow_catalog)
            if event:
                events.append(event)
        return events

    def _execute_command(self,command:Command, state:DialogueState, flow_catalog:FlowCatalog)->TaskEvent:
        if isinstance(command,StartFlowCommand):
            flow_id = command.flow
            flow:Flow = flow_catalog.get_flow_by_flow_id(flow_id)
            start_step:FlowStep = flow.get_start_step()

            task = TaskInstance(
                flow_id=flow_id,
                step_id=start_step.id,
                task_id=str(uuid.uuid4())
            )
            event:TaskEvent = state.tasks.start_task(task)
            return event

        if isinstance(command,SetSlotsCommand):
            state.tasks.active.slots.update(command.slots)
            return None

        if isinstance(command,ResumeTaskCommand):
            task_id = command.task_id
            event:TaskEvent = state.tasks.resume_task(task_id)
            return event

        if isinstance(command,CancelTaskCommand):
            task_id = command.task_id
            event:TaskEvent = state.tasks.cancel_task(task_id)
            return event

        raise Exception(f"Command {command} not implemented")
