from pydantic import BaseModel, Field
from typing import Optional
import uuid

class NotificacaoIn(BaseModel):
    mensagemId: Optional[str] = Field(default_factory=lambda: str(uuid.uuid4()), description="UUID opcional; se ausente, será gerado")
    conteudoMensagem: str
    tipoNotificacao: str  

    class Config:
        json_schema_extra = {
            "example": {
                "mensagemId": None,
                "conteudoMensagem": "Esta é uma mensagem de teste",
                "tipoNotificacao": "EMAIL"
            }
        }

class NotificacaoOut(BaseModel):
    traceId: str
    mensagemId: str
    status: str

class StatusDetalhado(BaseModel):
    traceId: str
    mensagemId: str
    conteudoMensagem: str
    tipoNotificacao: str
    status: str