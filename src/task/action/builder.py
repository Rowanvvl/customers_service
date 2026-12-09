from task.action.custom.logistics_tracking import LogisticsAction
from task.action.custom.order_status_query import OrderStatusAction
from task.action.registry import ActionRegistry


def registry_action(registry:ActionRegistry):
    registry.add(LogisticsAction())
    registry.add(OrderStatusAction())