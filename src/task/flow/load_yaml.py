"""
这个模块加载解析yaml，把yaml文件内容封装对象
"""
from pathlib import Path

import yaml

from task.flow.models import FlowCatalog, FlowSlot, Flow
from task.flow.steps import FlowStep


class FlowLoader:
    # 加载解析yaml文件方法
    def load(self,path:Path)->FlowCatalog:
        # 1 读取文件内容，字符串形式
        yaml_text = path.read_text(encoding='utf-8')
        # 2 使用pyyaml方法把字符串转换yaml对应字典形式
        flow_dict = yaml.safe_load(yaml_text)

        # 3 把pyyaml得到字典转换要求数据模型
        # dict[str,Any]  --> dict[str, Flow]、dict[str, FlowSlot]
        # 获取所有槽位数据 dict[str, FlowSlot]
        slots:dict[str, FlowSlot] = self._load_slots(flow_dict['slots'])

        # 获取所有流程数据 dict[str, Flow]
        # 两个参数
        ## 第一个参数：所有流程字典数据
        ## 第二个参数：所有槽位字典数据，因为流程只有槽位名称，根据槽位名称获取对应对象
        flows:dict[str, Flow] = self._load_flows(
                         flow_dict['flows'],slots)

        return FlowCatalog(
            flows=flows,
            slots=slots
        )

    # 把所有槽位数据转换 dict[str, FlowSlot]
    ## dict[str,dict]  -- dict[str, FlowSlot]
    def _load_slots(self,
             slots_data:dict[str,dict])->dict[str, FlowSlot]:
        slots: dict[str, FlowSlot] = {}
        # 遍历slots_data字典
        for slot_name,slot_data in slots_data.items():
            slots[slot_name] = FlowSlot(
                name=slot_name,
                **slot_data
            )
        return slots

    # 加载所有流程数据
    def _load_flows(self,
            flows_data:dict[str,dict],
            slots:dict[str, FlowSlot])->dict[str, Flow]:
        flows: dict[str, Flow] = {}
        # 遍历所有流程字典
        for flow_id,flow_data in flows_data.items():
            # 封装槽位数据
            flow_slots:list[FlowSlot] = [
                slots[step['slot_name']]
                for step in flow_data['steps']
                 if step['type'] == 'collect'
            ]

            steps:list[FlowStep] = [
                FlowStep.from_dict(step)
                for step in flow_data['steps']
            ]

            flow = Flow(
                id=flow_id,
                description=flow_data['description'],
                name=flow_data['name'],
                steps=steps,
                slots=flow_slots
            )
            flows[flow_id] = flow
        return flows

# 加载多个yaml文件
def load_many(self, paths: list[Path]) -> FlowCatalog:
    flows: dict[str, Flow] = {}
    slots: dict[str, FlowSlot] = {}

    list:list=[]
    for path in paths:
        catalog = self.load(path)
        # {a:1} .update  {b:2} =>  {a:1 , b:2}
        flows.update(catalog.flows)
        slots.update(catalog.slots)

        # [1,2].append [3,4] => [1,2,[3,4]]
        # list.append("")
        # # [1,2].extend [3,4] => [1,2,3,4]
        # list.extend("")
    return FlowCatalog(flows=flows, slots=slots)

if __name__ == '__main__':
    flow_loader = FlowLoader()
    path = Path(__file__).parents[3]/'flow_config'/'user_flows.yml'
    result = flow_loader.load(path)
    print(result)
