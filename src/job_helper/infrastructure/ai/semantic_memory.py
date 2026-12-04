import os
from collections.abc import Mapping
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any, Protocol

os.environ["MEM0_TELEMETRY"] = "False"
os.environ["MEM0_DIR"] = "data/mem0"

from mem0 import Memory  # noqa: E402

from job_helper.application.semantic_memory import OfferMemory  # noqa: E402

DEFAULT_CHAT_MODEL = "opencode-go/hy4-flash"
DEFAULT_QDRANT_URL = "http://127.0.0.1:6334"
EMBEDDING_MODEL = "text-embedding-3-small"
EMBEDDING_DIMS = 1536
COLLECTION_NAME = "shortlist_memory"
PROFILE_USER_ID = "local-profile"
OFFERS_USER_ID = "scored-offers"


class MemorySettingsError(Exception):
    pass


class SemanticMemoryError(Exception):
    pass


@dataclass(frozen=True, slots=True)
class MemorySettings:
    base_url: str
    api_key: str = field(repr=False)
    chat_model: str = DEFAULT_CHAT_MODEL
    embedding_model: str = field(default=EMBEDDING_MODEL, init=False)
    qdrant_url: str = DEFAULT_QDRANT_URL

    @classmethod
    def from_env(cls, environ: Mapping[str, str] | None = None) -> "MemorySettings":
        env = os.environ if environ is None else environ
        base_url = _required(env, "OPENCODE_BASE_URL")
        api_key = _required(env, "OPENCODE_API_KEY")
        chat_model = env.get("OPENCODE_CHAT_MODEL", "").strip() or DEFAULT_CHAT_MODEL
        return cls(base_url=base_url, api_key=api_key, chat_model=chat_model)


def _required(env: Mapping[str, str], name: str) -> str:
    value = env.get(name, "").strip()
    if not value:
        raise MemorySettingsError(f"Falta la variable {name}.")
    return value


class _Mem0Client(Protocol):
    def add(
        self,
        messages: list[dict[str, str]],
        *,
        user_id: str,
        metadata: dict[str, Any] | None = None,
        infer: bool = True,
    ) -> Any: ...

    def delete_all(self, *, user_id: str) -> Any: ...


class Mem0SemanticMemory:
    def __init__(self, memory: _Mem0Client) -> None:
        self._memory = memory

    def remember_profile(self, text: str) -> None:
        try:
            self._memory.delete_all(user_id=PROFILE_USER_ID)
            result = self._memory.add(
                [{"role": "user", "content": text}],
                user_id=PROFILE_USER_ID,
                infer=False,
            )
        except Exception as cause:
            raise _memory_error("el perfil", cause) from None
        _stored_or_raise(result, "el perfil")

    def remember_offer(self, record: OfferMemory) -> None:
        try:
            result = self._memory.add(
                [{"role": "user", "content": _offer_text(record)}],
                user_id=OFFERS_USER_ID,
                metadata={
                    "linkedin_id": record.linkedin_id,
                    "company": record.company,
                    "url": record.url,
                    "total": record.total,
                },
                infer=False,
            )
        except Exception as cause:
            raise _memory_error("la oferta", cause) from None
        _stored_or_raise(result, "la oferta")


def _offer_text(record: OfferMemory) -> str:
    description = record.description or "Sin descripción."
    return "\n".join([f"Título: {record.title}", f"Descripción: {description}"])


def _memory_error(subject: str, cause: BaseException) -> SemanticMemoryError:
    return SemanticMemoryError(
        f"La memoria semántica no pudo guardar {subject} ({type(cause).__name__})."
    )


def _stored_or_raise(result: Any, subject: str) -> None:
    results = result.get("results") if isinstance(result, Mapping) else None
    if not isinstance(results, list) or not any(
        isinstance(item, Mapping) and item.get("id") for item in results
    ):
        raise SemanticMemoryError(f"La memoria semántica no confirmó que guardó {subject}.")


def build_mem0_memory(settings: MemorySettings, *, history_db_path: Path) -> Memory:
    api = {"api_key": settings.api_key, "openai_base_url": settings.base_url}
    config = {
        "history_db_path": str(history_db_path),
        "llm": {
            "provider": "openai",
            "config": {"model": settings.chat_model, **api},
        },
        "embedder": {
            "provider": "openai",
            "config": {
                "model": settings.embedding_model,
                "embedding_dims": EMBEDDING_DIMS,
                **api,
            },
        },
        "vector_store": {
            "provider": "qdrant",
            "config": {
                "collection_name": COLLECTION_NAME,
                "embedding_model_dims": EMBEDDING_DIMS,
                "url": settings.qdrant_url,
            },
        },
    }
    os.environ["MEM0_TELEMETRY"] = "False"
    return Memory.from_config(config)
