from pathlib import Path

from pydantic_settings import BaseSettings, SettingsConfigDict

ENV_DIR = Path(__file__).parents[2]
ENV_FILE = ENV_DIR / '.env'
# 创建类，继承pydandic_settings
class Settings(BaseSettings):
    # 返回值命名固定model_config
    model_config = SettingsConfigDict(
        env_file=ENV_FILE,
        env_file_encoding='utf-8',
        # 配置文件中的值跟属性数量可以不一样
        extra='ignore'
    )
    # 对应配置文件，创建对应属性:类型
    LLM_MODEL:str
    llm_api_key: str
    llm_base_url: str

    # 数据库
    database_url: str
    # 商城 API
    commerce_api_base_url: str
    # 服务器
    app_host: str
    app_port: int

settings = Settings()

if __name__ == '__main__':
    print(settings.model_config)
    print(settings.llm_api_key)
    print(settings.llm_base_url)
