from chitchat.chitchat_handler import ChitChatHandler
from clarify.clarify_responder import ClarifyResponder
from engine.dialogue_engine import DialogueEngine
from plan.turn_planner import TurnPlanner
from plan.validator import TurnPlanValidator
from task.action.builder import registry_action
from task.action.registry import ActionRegistry
from task.action.runner import ActionRunner
from task.command.command_process import CommandProcessor
from task.flowexecutor.flow_executor import FlowExecutor
from task.response.response_render import ResponseRender
from task.task_handler import TaskHandler
from task.tasklifcycle.tasklifecycle import TaskLifecycleResponder


def build_engine()->DialogueEngine:
    action_registry = ActionRegistry()

    registry_action(action_registry)

    action_runner = ActionRunner(
        action_registry=action_registry,
    )

    flow_executor = FlowExecutor(
        response_render=ResponseRender(),
        action_runner=action_runner
    )

    task_handler = TaskHandler(
    command_processor = CommandProcessor(),
    task_lifecycle = TaskLifecycleResponder(),
    flow_executor = flow_executor
    )

    return DialogueEngine(
        turn_planner=TurnPlanner(),
        turn_plan_validator=TurnPlanValidator(),
        task_handler=task_handler,
        chit_chat=ChitChatHandler(),
        clarify_responder=ClarifyResponder()
    )