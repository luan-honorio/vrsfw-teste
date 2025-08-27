from fastapi import FastAPI, HTTPException
import uuid
from models import NotificacaoIn, NotificacaoOut, StatusDetalhado
from rabbitmq_mock import RabbitMQService
from memory_storage import storage
from consumers import iniciar_consumidores
import asyncio
from contextlib import asynccontextmanager

SEU_NOME = "vrsoft"

mock_queues = {
    f"fila.notificacao.entrada.{SEU_NOME}": [],
    f"fila.notificacao.retry.{SEU_NOME}": [],
    f"fila.notificacao.validacao.{SEU_NOME}": [],
    f"fila.notificacao.dlq.{SEU_NOME}": [],
}

@asynccontextmanager
async def lifespan(app: FastAPI):

    asyncio.create_task(iniciar_consumidores())
    yield

    await RabbitMQService.close_connection()

app = FastAPI(title="Sistema de Notificações Assíncronas", lifespan=lifespan)

@app.post("/api/notificar", response_model=NotificacaoOut, status_code=202)
async def enviar_notificacao(notificacao: NotificacaoIn):

    traceId = str(uuid.uuid4())
    

    mensagemId = notificacao.mensagemId or str(uuid.uuid4())
    

    storage.adicionar_notificacao(traceId, {
        "mensagemId": mensagemId,
        "conteudoMensagem": notificacao.conteudoMensagem,
        "tipoNotificacao": notificacao.tipoNotificacao,
        "status": "RECEBIDO"
    })
    

    mensagem = {
        "traceId": traceId,
        "mensagemId": mensagemId,
        "conteudoMensagem": notificacao.conteudoMensagem,
        "tipoNotificacao": notificacao.tipoNotificacao
    }
    
    
    mock_queues[f"fila.notificacao.entrada.{SEU_NOME}"].append(mensagem)
    print(f"Mensagem {traceId} adicionada à fila de entrada")
    
    await RabbitMQService.publish_message(
        f"fila.notificacao.entrada.{SEU_NOME}",
        mensagem
    )
    
    return NotificacaoOut(
        mensagemId=mensagemId,
        traceId=traceId,
        status="RECEBIDO"
    )

@app.get("/api/notificacao/status/{traceId}", response_model=StatusDetalhado)
async def consultar_status(traceId: str):

    notificacao = storage.obter_notificacao(traceId)
    
    if not notificacao:
        raise HTTPException(status_code=404, detail="Notificação não encontrada")
    
    return StatusDetalhado(
        traceId=traceId,
        mensagemId=notificacao['mensagemId'],
        conteudoMensagem=notificacao['conteudoMensagem'],
        tipoNotificacao=notificacao['tipoNotificacao'],
        status=notificacao['status']
    )

@app.get("/health")
async def health_check():
    return {"status": "healthy", "message": "Sistema funcionando com mock RabbitMQ"}

@app.get("/debug/notificacoes")
async def debug_notificacoes():

    return storage.obter_todas()

@app.get("/debug/filas")
async def debug_filas():
    return {
        "entrada": len(mock_queues[f"fila.notificacao.entrada.{SEU_NOME}"]),
        "retry": len(mock_queues[f"fila.notificacao.retry.{SEU_NOME}"]),
        "validacao": len(mock_queues[f"fila.notificacao.validacao.{SEU_NOME}"]),
        "dlq": len(mock_queues[f"fila.notificacao.dlq.{SEU_NOME}"]),
        "total_notificacoes": len(storage.obter_todas())
    }

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)