from pydantic_settings import BaseSettings, SettingsConfigDict

class Settings(BaseSettings):
    app_name : str = "Lenden Voice"
    app_env : str = "development"
    debug : bool = True

    database_url:str

    gemini_api_key: str = ""
    gemini_model: str = "gemini-2.5-flash"

    frontend_url: str = "http://localhost:5173"

    model_config=SettingsConfigDict(
        env_file=".env",
        case_sensitive=False,
        extra="ignore"
    )

settings = Settings()