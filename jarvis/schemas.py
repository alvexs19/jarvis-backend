from typing import Literal

from pydantic import BaseModel, ConfigDict, Field


class CommandRequest(BaseModel):
    model_config = ConfigDict(str_strip_whitespace=True)

    command: str = Field(min_length=1, max_length=2000)


class CommandResponse(BaseModel):
    acao: Literal["responder", "abrir", "salvar"]
    alvo: str


class MemoryRequest(BaseModel):
    model_config = ConfigDict(str_strip_whitespace=True)

    key: str = Field(min_length=1, max_length=200)
    value: str = Field(min_length=1, max_length=5000)


class MemoryResponse(MemoryRequest):
    pass
