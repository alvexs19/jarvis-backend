import os
from dataclasses import dataclass
from pathlib import Path


@dataclass(frozen=True)
class Settings:
    database_path: Path
    groq_api_key: str | None = None
    groq_model: str = "llama-3.3-70b-versatile"

    @classmethod
    def from_env(cls) -> "Settings":
        api_key = os.getenv("GROQ_API_KEY", "").strip()
        return cls(
            database_path=Path(os.getenv("JARVIS_DATABASE_PATH", "memoria.db")),
            groq_api_key=api_key or None,
            groq_model=os.getenv("GROQ_MODEL", "llama-3.3-70b-versatile"),
        )
