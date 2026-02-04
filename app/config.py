from pathlib import Path
from pydantic import Field
from pydantic_settings import BaseSettings,SettingsConfigDict

class Setting(BaseSettings):
    # to tells Settings to read values from a .env file 
    model_config = SettingsConfigDict(
        env_file=Path(".env"),
        env_file_encoding="utf-8",
        case_sensitive=False,
        extra="ignore",
    )

    app_name: str = Field(default="llm-knowledge-platform",alias= "APP_NAME")
    env:str=Field(default="dev",alias="ENV")
    log_level:str=Field(default="INFO",alias="LOG_LEVEL")
     #directories used in phase 1
    data_dir:Path=Field(default=Path("./data"),alias="DATA_DIR")
    docs_dir:Path=Field(default=Path("./data/documents"),alias="DOCS_DIR")
    vector_dir:Path=Field(default=Path("./data/vectorstores"),alias="VECTOR_DIR")
    log_dir:Path=Field(default=Path("./logs"),alias="LOG_DIR")
    
    groq_api_key: str = Field(default="", alias="GROQ_API_KEY")
    groq_model: str = Field(default="llama-3.1-8b-instant", alias="GROQ_MODEL")
    groq_temperature: float = Field(default=0.2, alias="GROQ_TEMPERATURE")
    groq_max_tokens: int = Field(default=700, alias="GROQ_MAX_TOKENS")

# global settings object
settings = Setting()

def ensure_dirs():  
    """
    Create required directories if they don't exist.
    This prevents errors later when you save files.
    """
    settings.data_dir.mkdir(parents=True, exist_ok=True)
    settings.docs_dir.mkdir(parents=True, exist_ok=True)
    settings.vector_dir.mkdir(parents=True, exist_ok=True)
    settings.log_dir.mkdir(parents=True, exist_ok=True)