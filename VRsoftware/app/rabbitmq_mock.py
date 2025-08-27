import asyncio
import json
import random
from typing import Optional

class RabbitMQService:
    _connected = True
    _mock_messages = {}  
    
    @classmethod
    async def get_connection(cls):
        return cls()
    
    @classmethod
    async def get_channel(cls):
        return cls()
    
    @classmethod
    async def publish_message(cls, queue_name: str, message: dict):
      
        print(f"[MOCK] Publicando na fila {queue_name}:")
        print(f"Mensagem: {json.dumps(message, indent=2)}")
        
       
        if queue_name not in cls._mock_messages:
            cls._mock_messages[queue_name] = []
        cls._mock_messages[queue_name].append(message)
        
        await asyncio.sleep(0.1)
        return True
    
    @classmethod
    async def close_connection(cls):
        print("[MOCK] Conexão fechada")
        cls._connected = False
    
    @classmethod
    def get_mock_messages(cls, queue_name: str):
      
        return cls._mock_messages.get(queue_name, [])
    
    @classmethod
    def clear_mock_messages(cls):
       
        cls._mock_messages = {}