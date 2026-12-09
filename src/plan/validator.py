
from domain.state import DialogueState, TaskInstance
from prompts.command import Command, StartFlowCommand, ResumeTaskCommand, CancelTaskCommand
from prompts.models import TurnPlan, TurnPlanValidationResult, ClarifyReason, TaskTurnPlan
from task.flow.models import FlowCatalog


class TurnPlanValidator:
    def validate(self, turn_plan:TurnPlan,
                 state:DialogueState,
                 flow_catalog:FlowCatalog)->TurnPlanValidationResult:
        tracks:list[str] = []

        if turn_plan.task is not None:
            tracks.append("task")

        if turn_plan.knowledge is not None:
            tracks.append("knowledge")

        if turn_plan.chitchat is not None:
            tracks.append("chitchat")

        if not tracks:
            return TurnPlanValidationResult(
                valid=False,
                reason=ClarifyReason.MISSING_TRACK
            )

        if len(tracks) > 1:
            return TurnPlanValidationResult(
                valid=False,
                reason=ClarifyReason.MULTIPLE_TRACKS
            )

        track = tracks[0]
        if track == "task":
            return self._validate_task(
                state=state,
                flow_catalog=flow_catalog,
                task=turn_plan.task,
            )
        if track == "knowledge":
            return self._validate_knowledge()

        if track == "chitchat":
            return TurnPlanValidationResult(valid=True)

    def _validate_task(self, state:DialogueState,flow_catalog:FlowCatalog,
                       task:TaskTurnPlan)->TurnPlanValidationResult:
        commands:list[Command] = task.commands
        if not commands:
            return TurnPlanValidationResult(
                valid=False,
                reason=ClarifyReason.MISSING_TASK_COMMANDS
            )

        for command in commands:
            if isinstance(command, StartFlowCommand):
                flow_id = command.flow
                if flow_id not in flow_catalog.flows:
                    return TurnPlanValidationResult(
                        valid=False,
                        reason=ClarifyReason.INVALID_TASK_COMMAND
                    )
            if isinstance(command, ResumeTaskCommand):
                task_id = command.task_id
                paused:list[TaskInstance] = state.tasks.paused
                paused_task_id = [
                    paused_task.task_id for paused_task in paused
                ]
                if task_id not in paused_task_id:
                    return TurnPlanValidationResult(
                        valid=False,
                        reason=ClarifyReason.INVALID_TASK_COMMAND
                    )

            if isinstance(command, CancelTaskCommand):
                paused_task_id = [
                    paused_task.task_id for paused_task in state.tasks.paused
                ]

                if state.tasks.active:
                    paused_task_id.append(state.tasks.active.task_id)

                if command.task_id not in paused_task_id:
                    return TurnPlanValidationResult(
                        valid=False,
                        reason=ClarifyReason.INVALID_TASK_COMMAND
                    )
        return TurnPlanValidationResult(
            valid=True
        )


    def _validate_knowledge(self) -> TurnPlanValidationResult:
        return TurnPlanValidationResult(valid=True)