from pydantic_settings import BaseSettings
from typing import Optional


class Settings(BaseSettings):
    # DeepSeek API 配置
    deepseek_api_key: str
    deepseek_base_url: str = "https://api.deepseek.com/v1/chat/completions"
    
    # 应用配置
    app_name: str = "AI 标书生成助手"
    debug: bool = True
    
    # 文件处理配置
    upload_dir: str = "./uploads"
    file_retention_hours: int = 24
    max_file_size_mb: int = 50
    
    # 模型配置
    model_name: str = "deepseek-chat"
    max_context_length: int = 128000
    
    # 生成配置
    concise_response_max_words: int = 200
    detailed_response_min_words: int = 800
    detailed_response_max_words: int = 1500
    
    class Config:
        env_file = ".env"
        env_file_encoding = "utf-8"


# 创建全局配置实例
settings = Settings()
