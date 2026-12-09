"""
    创建llm对象
"""
from langchain.chat_models import init_chat_model

from config.config import settings

llm = init_chat_model(
    model=settings.LLM_MODEL,
    model_provider="openai",
    api_key=settings.llm_api_key,
    base_url=settings.llm_base_url,

)

if __name__ == '__main__':
    print(llm.invoke("你是什么模型").content)