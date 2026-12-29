from pydantic import model_validator
from pydantic_settings import BaseSettings, SettingsConfigDict
from pathlib import Path
import os

# Trouver le répertoire backend (parent du dossier app)
BASE_DIR = Path(__file__).resolve().parent.parent.parent
ENV_FILE = BASE_DIR / ".env"

# Debug: vérifier le chemin
if not ENV_FILE.exists():
    # Essayer avec le répertoire courant
    current_dir = Path(os.getcwd())
    if (current_dir / ".env").exists():
        ENV_FILE = current_dir / ".env"
    elif (current_dir.parent / ".env").exists():
        ENV_FILE = current_dir.parent / ".env"


class Settings(BaseSettings):
    """Application settings."""
    
    debug: bool = True
    host: str = "0.0.0.0"
    port: int = 8000
    
    # Database
    database_dir: str = "data"  # Directory for SQLite database
    
    # SerperDev API
    serper_api_key: str = ""
    
    # LLM Provider Configuration
    llm_provider: str = "ollama"  # Options: ollama, deepseek, openai, anthropic, claude
    ollama_base_url: str = "http://localhost:11434"
    ollama_model: str = "qwen2.5:7b"
    deepseek_api_key: str = ""
    deepseek_base_url: str = "https://api.deepseek.com"
    openai_api_key: str = ""
    anthropic_api_key: str = ""
    claude_code_oauth_token: str = ""
    claude_model: str = "claude-sonnet-5-6"
    anthropic_model: str = "claude-opus-5-6"
    daily_request_limit: int = 200
    visitor_minute_limit: int = 10

    # Sign in with Google: offered only when both are set
    google_client_id: str = ""
    google_client_secret: str = ""
    public_url: str = "https://buybuddy.rayyanoumlil.com"

    @model_validator(mode="after")
    def google_is_complete(self):
        if bool(self.google_client_id) != bool(self.google_client_secret):
            raise ValueError("GOOGLE_CLIENT_ID and GOOGLE_CLIENT_SECRET must be set together")
        return self

    @property
    def google_sign_in(self) -> bool:
        return bool(self.google_client_id)

    @property
    def live_search(self) -> bool:
        llm_keys = {
            "anthropic": self.anthropic_api_key,
            "claude": self.claude_code_oauth_token,
            "openai": self.openai_api_key,
            "deepseek": self.deepseek_api_key,
            "ollama": self.ollama_base_url,
        }
        return bool(self.serper_api_key and llm_keys.get(self.llm_provider.lower()))
    
    model_config = SettingsConfigDict(
        env_file=str(ENV_FILE),
        case_sensitive=False,
        env_file_encoding='utf-8',
        extra='ignore'  # Ignore extra fields from .env (like old Google PSE keys)
    )


# Charger aussi depuis le .env directement si disponible
if ENV_FILE.exists():
    from dotenv import load_dotenv
    load_dotenv(ENV_FILE)

settings = Settings()

