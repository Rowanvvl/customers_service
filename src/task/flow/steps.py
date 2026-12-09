from dataclasses import dataclass, field
from enum import Enum
from typing import Any

from task.flow.links import FlowStepLink, StaticLink, ConditionalLink, FallbackLink
from task.flow.response import ResponseTemplate


class FlowStepType(Enum):
    START = "start"
    ACTION = "action"
    RESPONSE = "response"
    COLLECT = "collect"
    END = "end"

@dataclass
class FlowStep:
    id: str
    type: FlowStepType
    next: list[FlowStepLink] = field(default_factory=list)

    @classmethod
    def base_fields(cls, flow_step_data: dict[str, Any]) -> dict[str, Any]:
        return {
            'id': flow_step_data['id'],
            'type': FlowStepType(flow_step_data['type']),
            'next': cls._build_links(flow_step_data['next'])}

    """
    根据传入步骤字典，获取步骤类型，创建类型对应对象
    # 步骤类型是collect，创建CollectSlotStep对象
    #          start，创建StartFlowStep
    """
    # flow_step_data: 传入步骤字典数据
    @classmethod   # 前向引用
    def from_dict(cls,
            flow_step_data: dict[str, Any]) -> "FlowStep":
        # 获取步骤类型   collect
        flow_type = flow_step_data['type']
        # 根据类型找到对应类  CollectSlotStep
        clz = TYPE_TO_STEP_CLASS[flow_type]
        # clz对象创建  CollectSlotStep对象
        return clz.from_dict(flow_step_data)

    # 跳转到下一步封装对应对象
    # 无条件跳转 和有条件跳转
    @classmethod
    def _build_links(cls,next_data:str | list[dict])-> list[FlowStepLink]:
        # 当前是无条件跳转
        if isinstance(next_data, str):
            return [StaticLink(target=next_data)]
        else: # 有条件跳转
            link_list:list[FlowStepLink] = []
            # 遍历
            for link_data in next_data:
                # 如果 if then  封装 ConditionalLink
                if 'if' in link_data:
                    link_list.append(
                        ConditionalLink(
                            condition=link_data['if'],
                            target=link_data['then']
                        )
                    )
                else: # 如果else 封装FallbackLink
                    link_list.append(
                        FallbackLink(
                            target=link_data['else']
                        )
                    )
            return link_list


@dataclass
class StartFlowStep(FlowStep):

    @classmethod
    def from_dict(cls,flow_step_data: dict[str, Any])-> "StartFlowStep":
        return cls(
            **FlowStep.base_fields(flow_step_data),
        )


@dataclass
class ActionFlowStep(FlowStep):
    action: str = ""

    @classmethod
    def from_dict(cls,flow_step_data: dict[str, Any])-> "ActionFlowStep":
        return cls(
            **FlowStep.base_fields(flow_step_data),
            action=flow_step_data['action']
        )

@dataclass
class ResponseFlowStep(FlowStep):
    template: ResponseTemplate = field(default_factory=ResponseTemplate)

    @classmethod
    def from_dict(cls, flow_step_data: dict[str, Any]) -> "ResponseFlowStep":
        return cls(
            **FlowStep.base_fields(flow_step_data),
            template=ResponseTemplate.from_dict(
                        flow_step_data['template'])
        )

@dataclass
class CollectSlotStep(FlowStep):
    slot_name: str = ""
    template: ResponseTemplate = field(default_factory=ResponseTemplate)

    @classmethod
    def from_dict(cls, flow_step_data: dict[str, Any]) -> "CollectSlotStep":
        # 加载逻辑
        return cls(
            **FlowStep.base_fields(flow_step_data),
            slot_name=flow_step_data['slot_name'],
            template=ResponseTemplate.from_dict(
                    flow_step_data['template']))

@dataclass
class EndFlowStep(FlowStep):

    @classmethod
    def from_dict(cls, flow_step_data: dict[str, Any]) -> "EndFlowStep":
        return cls(**FlowStep.base_fields(flow_step_data))

TYPE_TO_STEP_CLASS = {
    'start': StartFlowStep,
    'collect': CollectSlotStep,
    'response': ResponseFlowStep,
    'action': ActionFlowStep,
    'end': EndFlowStep
}
