from chitchat.chitchat_handler import ChitChatHandler
from clarify.clarify_responder import ClarifyResponder
from engine.dialogue_engine import DialogueEngine
from knowledge import knowledge_handler
from knowledge.provider import ApiOrderProvider, ApiProductProvider, FAQProvider, RAGProvider
from knowledge.registry import KnowledgeRegistry
from knowledge.responder import KnowledgeResponder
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

    registry = KnowledgeRegistry(
        provider_objects=[
            ApiOrderProvider(),
            ApiProductProvider(),
            FAQProvider(),
            RAGProvider()
        ]
    )

    know_handler = knowledge_handler.KnowledgeHandler(
        responder=KnowledgeResponder(),
        registry=registry
    )

    return DialogueEngine(
        turn_planner=TurnPlanner(),
        turn_plan_validator=TurnPlanValidator(),
        task_handler=task_handler,
        chit_chat=ChitChatHandler(),
        clarify_responder=ClarifyResponder(),
        know_handler=know_handler
    )