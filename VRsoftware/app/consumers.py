import asyncio
import random
from memory_storage import storage
from rabbitmq_mock import RabbitMQService
import json

SEU_NOME = "vrsoft"

mock_queues = {
    f"fila.notificacao.entrada.{SEU_NOME}": [],
    f"fila.notificacao.retry.{SEU_NOME}": [],
    f"fila.notificacao.validacao.{SEU_NOME}": [],
    f"fila.notificacao.dlq.{SEU_NOME}": [],
}

async def processar_mensagem_entrada():

    print("Iniciando processador de entrada...")
    while True:
        await asyncio.sleep(2)
        fila_entrada = mock_queues[f"fila.notificacao.entrada.{SEU_NOME}"]
        
        if fila_entrada:
            mensagem = fila_entrada.pop(0)
            traceId = mensagem['traceId']
            
            print(f"Mensagem {traceId} adicionada à fila de entrada")
            
       
            if random.random() < 0.12:
                print(f"Falha no processamento inicial para traceId: {traceId}")
                storage.atualizar_status(traceId, "FALHA_PROCESSAMENTO_INICIAL")
                
                mock_queues[f"fila.notificacao.retry.{SEU_NOME}"].append(mensagem)
                print(f"Mensagem {traceId} enviada para retry")
                
            else:

                await asyncio.sleep(random.uniform(1, 1.5))
                print(f"Processamento intermediário para traceId: {traceId}")
                storage.atualizar_status(traceId, "PROCESSADO_INTERMEDIARIO")
                
                
                mock_queues[f"fila.notificacao.validacao.{SEU_NOME}"].append(mensagem)
                print(f"Mensagem {traceId} enviada para validação")

async def processar_mensagem_retry():

    print("Iniciando processador de retry...")
    while True:
        await asyncio.sleep(3)
        fila_retry = mock_queues[f"fila.notificacao.retry.{SEU_NOME}"]
        
        if fila_retry:
            mensagem = fila_retry.pop(0)
            traceId = mensagem['traceId']
            
            print(f"Processando retry para traceId: {traceId}")
            
            if random.random() < 0.2:
                print(f"Falha final no reprocessamento para traceId: {traceId}")
                storage.atualizar_status(traceId, "FALHA_FINAL_REPROCESSAMENTO")
                
             
                mock_queues[f"fila.notificacao.dlq.{SEU_NOME}"].append(mensagem)
                print(f"Mensagem {traceId} enviada para DLQ")
                
            else:
                print(f"Reprocessamento bem-sucedido para traceId: {traceId}")
                storage.atualizar_status(traceId, "REPROCESSADO_COM_SUCCESSO")
                
                
                mock_queues[f"fila.notificacao.validacao.{SEU_NOME}"].append(mensagem)
                print(f"Mensagem {traceId} enviada para validação")

async def processar_mensagem_validacao():
  
    print("Iniciando processador de validação...")
    while True:
        await asyncio.sleep(2)
        fila_validacao = mock_queues[f"fila.notificacao.validacao.{SEU_NOME}"]
        
        if fila_validacao:
            mensagem = fila_validacao.pop(0)
            traceId = mensagem['traceId']
            tipo = mensagem['tipoNotificacao']
            
            print(f"Processando envio para traceId: {traceId} (Tipo: {tipo})")
            
           
            await asyncio.sleep(random.uniform(0.5, 1.0))
            
           
            if random.random() < 0.05:
                print(f"falha no envio final para traceId: {traceId}")
                storage.atualizar_status(traceId, "FALHA_ENVIO_FINAL")
             
                mock_queues[f"fila.notificacao.dlq.{SEU_NOME}"].append(mensagem)
                print(f"Mensagem {traceId} enviada para DLQ")
                
            else:
                print(f"Envio bem-sucedido para traceId: {traceId}")
                storage.atualizar_status(traceId, "ENVIADO_SUCESSO")

async def consumidor_dlq():
   
    print("Iniciando consumidor DLQ...")
    while True:
        await asyncio.sleep(5)
        fila_dlq = mock_queues[f"fila.notificacao.dlq.{SEU_NOME}"]
        
        if fila_dlq:
            mensagem = fila_dlq.pop(0)
            traceId = mensagem['traceId']
            print(f"DLQ: Mensagem {traceId} não será mais processada")

async def iniciar_consumidores():
   
    print("niciando processadores de mensagens...")
    await asyncio.gather(
        processar_mensagem_entrada(),
        processar_mensagem_retry(),
        processar_mensagem_validacao(),
        consumidor_dlq()
    )