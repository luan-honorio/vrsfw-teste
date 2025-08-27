import pytest
from unittest.mock import AsyncMock, patch
from rabbitmq_mock import RabbitMQService  
import json

@pytest.mark.asyncio
async def test_publish_message():

    RabbitMQService.clear_mock_messages()
    

    queue_name = "fila.teste.vrsoft"
    message_data = {
        "traceId": "test-uuid-123",
        "mensagemId": "msg-123",
        "conteudoMensagem": "Teste de mensagem",
        "tipoNotificacao": "EMAIL"
    }
    
    result = await RabbitMQService.publish_message(queue_name, message_data)
    
    assert result == True
    
    messages = RabbitMQService.get_mock_messages(queue_name)
    assert len(messages) == 1
    assert messages[0]["traceId"] == "test-uuid-123"
    assert messages[0]["mensagemId"] == "msg-123"
    assert messages[0]["conteudoMensagem"] == "Teste de mensagem"
    assert messages[0]["tipoNotificacao"] == "EMAIL"