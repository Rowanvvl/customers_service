import time
import uuid
from dataclasses import dataclass, field

from anyio import TaskCancelled
from anyio._backends._asyncio import TaskState

from domain.message import UserMessage, BotMessage
from task.command.task_event import TaskEvent, TaskRef, TaskSwitched, TaskStarted, TaskResumed, TaskCanceled


# 一轮对话，一个问题对应一个或者多个回答
@dataclass
class Turn:
    turn_id: str
    # 用户提问
    user_message: UserMessage
    # 客服回复
    bot_message: list[BotMessage]=field(default_factory=list)

# 会话对象
@dataclass
class Session:
    # session的id，区别不同session
    session_id: str
    # session创建时间戳
    started_at: float
    # session最后一次活跃时间
    last_activity_at: float
    # 关闭时间
    closed_at: float | None = None
    # 每个session会话多轮对话
    turns:list[Turn]=field(default_factory=list)

# 对象类型消息
@dataclass
class FocusedObject:
    type:str #  order   product
    id:str
    title:str | None=None
    attributes:dict=field(default_factory=dict)

# 三种能力都有数据：任务流程、知识问答、闲聊
@dataclass
class SharedState:
    # 对象类型消息
    focused_object: FocusedObject | None = None
    # 多个会话数据
    sessions: list[Session] = field(default_factory=list)

    # 创建新的session
    def create_new_session(self):
        # 创建session对象
        now = time.time()
        session = Session(
            session_id=str(uuid.uuid4()),
            started_at=now,
            last_activity_at=now,
        )
        # 放到sessions
        self.sessions.append(session)

# 某个任务流程步骤相关数据
@dataclass
class TaskInstance:
    # 流程id，对应yaml文件  refund_request
    flow_id: str
    # 步骤id ,比如 start
    step_id: str | None = None
    # 当前任务id
    task_id: str = field(default_factory=lambda: str(uuid.uuid4()))

    # task_id: str | None = None
    # 槽位数据字典  {order_number : a10098765}
    slots: dict= field(default_factory=dict)

    def get_task_ref(self)->TaskRef:
        return TaskRef(
            flow_id=self.flow_id,
            task_id=self.task_id
        )


# 任务流程特有数据，流程步骤数据
@dataclass
class TaskState:
    # 当前正在运行（活跃）的任务
    active: TaskInstance | None = None
    # 中断（暂停）的任务
    paused: list[TaskInstance] = field(default_factory=list)

    def start_task(self, task:TaskInstance)-> TaskEvent:
        if self.active:
            previous = self.active.get_task_ref()
            self.paused.append(self.active)
            self.active = task

            return TaskSwitched(
                previous=previous,
                current=self.active.get_task_ref()
            )

        else:
            self.active = task
            return TaskStarted(
                task=self.active.get_task_ref(),
            )

    def resume_task(self, task_id)-> TaskEvent:
        target_task = None
        for idx,task in enumerate(self.paused):
            if task.task_id == task_id:
                target_task = self.paused.pop(idx)
                break
        if target_task is None:
            raise ValueError(f"Task {task_id} not found in paused tasks")

        if self.active:
            previous = self.active.get_task_ref()
            self.paused.append(self.active)
            self.active = target_task
            return TaskSwitched(
                previous=previous,
                current=self.active.get_task_ref()
            )
        else:
            self.active = target_task
            return TaskResumed(
                task=self.active.get_task_ref(),
            )

    def cancel_task(self, task_id)-> TaskEvent:
        if (self.active is not None and self.active.task_id == task_id):
            target_task = self.active.get_task_ref()
            self.active = None
            return TaskCanceled(
                task=target_task,
            )
        else:
            for pause in self.paused:
                if pause.task_id == task_id:
                    target_task = pause.get_task_ref()
                    self.paused.remove(pause)
                    return TaskCanceled(
                        task=target_task
                    )
        raise Exception(f"Task not found")


@dataclass
class DialogueState:
    # 用户id
    sender_id: str
    # 三种能力都有数据：任务流程、知识问答、闲聊
    shared: SharedState=field(default_factory=SharedState)
    # 任务流程特有数据，流程步骤数据
    tasks: TaskState=field(default_factory=TaskState)

    # 清除当前任务
    def clear_current_task(self):
        self.shared.focused_object = None
        self.tasks.active=None
        self.tasks.paused.clear()