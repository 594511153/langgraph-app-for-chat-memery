from pydantic import BaseModel
import os


class Settings(BaseModel):
    app_name: str = "Chat Web App"
    host: str = os.getenv("APP_HOST", "0.0.0.0")
    port: int = int(os.getenv("APP_PORT", "8000"))
    data_file: str = os.getenv("APP_DATA_FILE", "backend/data/store.json")

    # OpenAI-compatible config
    openai_base_url: str = os.getenv("OPENAI_BASE_URL", "").strip()
    openai_api_key: str = os.getenv("OPENAI_API_KEY", "").strip()
    openai_model: str = os.getenv("OPENAI_MODEL", "").strip()
    openai_timeout: int = int(os.getenv("OPENAI_TIMEOUT", "120"))

    @property
    def llm_enabled(self) -> bool:
        return bool(self.openai_base_url and self.openai_model)


settings = Settings()
