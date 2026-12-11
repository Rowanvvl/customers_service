"""
    具体路由方法
"""
import uuid
from dataclasses import asdict

from fastapi import APIRouter, Depends

from api.dependence import get_dialogue_service
from api.schemas import ChatRequest, ChatResponse, ChatMessage, ChatObject, HistoryResponse, HistoryMessage
from domain.message import UserMessage, ProcessResult, MessageType, MessageObject
from domain.state import DialogueState, Session, Turn
from service.dialogue_service import DialogueService

chat_router = APIRouter()


def _build_user_message(chat_request):
    return UserMessage(
        sender_id=chat_request.sender_id,
        message_id=chat_request.message_id if chat_request.message_id else str(uuid.uuid4()),
        type=MessageType.TEXT if chat_request.text else MessageType.OBJECT,
        text=chat_request.text if chat_request.text else None,
        object=MessageObject(
            id=chat_request.object.id,
            type=chat_request.object.type,
            title=chat_request.object.title,
            attributes=chat_request.object.attributes,
        )if chat_request.object else None,
    )


def _build_chat_response(process_result):
    return ChatResponse(
        sender_id=process_result.sender_id,
        message_id=process_result.message_id,
        messages=[
            ChatMessage(
                text=bot_message.text,
                object=ChatObject(
                    **asdict(bot_message.object)
                )if bot_message.object else None
            )
            for bot_message in process_result.messages
        ]
    )


@chat_router.post("/api/chat")
async def chat(chat_request: ChatRequest,
               dialogue_service:DialogueService=Depends(get_dialogue_service))->ChatResponse:
    # 获取前端用户发过来的消息,封装到ChatRequest对象中
    # ChatRequest对象转换Service层要求类型数据模型
    # api:ChatRequest --> service:UserMessage
    user_message:UserMessage = _build_user_message(chat_request)
    # 注入Service对象，调用service方法实现具体操作业务
    process_result:ProcessResult = await dialogue_service.process_message(user_message)

    # 获取service层调用业务方法返回结果，把service返回结果转换api层数据模型
    chat_response:ChatResponse = _build_chat_response(process_result)

    # 返回转换api层数据模型对象结果
    return chat_response

    # 测试
    # return ChatResponse(
    #     sender_id=chat_request.sender_id,
    #     message_id=str(uuid.uuid4().hex),
    #     messages=[
    #         ChatMessage(
    #             text="hello",
    #             object=None
    #         )
    #     ]
    # )

@chat_router.get("/api/chat/history")
async def chat_history(sender_id:str,dialogue_service:DialogueService=Depends(get_dialogue_service))->HistoryResponse:
    history_state:DialogueState=await dialogue_service.get_history_data(sender_id)

    messages:list[HistoryMessage]=[]
    sessions:list[Session]= history_state.shared.sessions
    for session in sessions:
        turns:list[Turn]=session.turns
        for turn in turns:
            messages.append(HistoryMessage(
                role="user",
                text=turn.user_message.text,
                object=ChatObject(
                    **asdict(turn.user_message.object)
                )if turn.user_message.object else None,
            ))

            messages.extend([
                HistoryMessage(
                    role="bot",
                    text=bot_message.text,
                    object=None
                )
                for bot_message in turn.bot_message
            ])

    return HistoryResponse(
        sender_id=sender_id,
        messages=messages,
    )
