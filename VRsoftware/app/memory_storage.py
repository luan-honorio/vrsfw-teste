from typing import Dict

class MemoryStorage:
    _instance = None
    notificacoes: Dict[str, dict] = {}
    
    def __new__(cls):
        if cls._instance is None:
            cls._instance = super(MemoryStorage, cls).__new__(cls)
        return cls._instance
    
    def adicionar_notificacao(self, traceId: str, dados: dict):
        self.notificacoes[traceId] = dados
    
    def atualizar_status(self, traceId: str, status: str):
        if traceId in self.notificacoes:
            self.notificacoes[traceId]['status'] = status
    
    def obter_notificacao(self, traceId: str) -> dict:
        return self.notificacoes.get(traceId)
    
    def obter_todas(self) -> Dict[str, dict]:
        return self.notificacoes

# Instância global
storage = MemoryStorage()