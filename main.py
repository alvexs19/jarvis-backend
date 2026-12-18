from collections.abc import AsyncGenerator
from contextlib import asynccontextmanager

from fastapi import FastAPI, HTTPException, Response, status

from jarvis.assistant import AssistantProviderError, AssistantService
from jarvis.config import Settings
from jarvis.memory import MemoryStore
from jarvis.schemas import (
    CommandRequest,
    CommandResponse,
    MemoryRequest,
    MemoryResponse,
)


def create_app(settings: Settings | None = None) -> FastAPI:
    application_settings = settings or Settings.from_env()
    memory_store = MemoryStore(application_settings.database_path)
    assistant = AssistantService(application_settings, memory_store)

    @asynccontextmanager
    async def lifespan(_: FastAPI) -> AsyncGenerator[None, None]:
        memory_store.initialize()
        yield

    app = FastAPI(
        title="Jarvis Backend",
        description="API extensível para comandos e memória do assistente Jarvis.",
        version="0.2.0",
        lifespan=lifespan,
    )
    app.state.memory_store = memory_store
    app.state.assistant = assistant

    @app.get("/health")
    def health() -> dict[str, str]:
        mode = "groq" if application_settings.groq_api_key else "local"
        return {"status": "ok", "ai": mode}

    @app.post("/jarvis", response_model=CommandResponse)
    @app.post("/api/v1/jarvis", response_model=CommandResponse)
    def handle_command(request: CommandRequest) -> CommandResponse:
        try:
            return assistant.process(request.command)
        except AssistantProviderError as error:
            raise HTTPException(
                status_code=status.HTTP_502_BAD_GATEWAY,
                detail=str(error),
            ) from error

    @app.get("/api/v1/memories", response_model=list[MemoryResponse])
    def list_memories() -> list[MemoryResponse]:
        return [MemoryResponse(**memory) for memory in memory_store.list_all()]

    @app.post(
        "/api/v1/memories",
        response_model=MemoryResponse,
        status_code=status.HTTP_201_CREATED,
    )
    def save_memory(request: MemoryRequest) -> MemoryResponse:
        memory_store.save(request.key, request.value)
        return MemoryResponse(key=request.key, value=request.value)

    @app.delete("/api/v1/memories/{key}", status_code=status.HTTP_204_NO_CONTENT)
    def delete_memory(key: str) -> Response:
        if not memory_store.delete(key):
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Memória não encontrada.",
            )
        return Response(status_code=status.HTTP_204_NO_CONTENT)

    return app


app = create_app()