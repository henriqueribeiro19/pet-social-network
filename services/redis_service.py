"""
Redis Service - Cache Inteligente e Sessões
Estratégias de cache para otimização de performance

CASOS DE USO:
1. Cache de queries frequentes (lista de pets, estatísticas)
2. Sessões de usuário
3. Rate limiting
4. Contadores em tempo real
5. Filas de processamento
"""

import redis.asyncio as redis
import json
import os
from typing import Any, Optional, List

class RedisService:
    def __init__(self):
        redis_host = os.getenv("REDIS_HOST", "localhost")
        redis_port = int(os.getenv("REDIS_PORT", "6379"))
        redis_password = os.getenv("REDIS_PASSWORD", None)
        
        self.redis = redis.Redis(
            host=redis_host,
            port=redis_port,
            password=redis_password,
            decode_responses=True,
            socket_timeout=5,
            socket_connect_timeout=5
        )
        
        # TTL strategies por tipo de dado
        self.TTL_HOMEPAGE = 120        # 2 minutos (dados que mudam pouco)
        self.TTL_PET_DETAIL = 300      # 5 minutos
        self.TTL_STATISTICS = 60       # 1 minuto (atualizado frequentemente)
        self.TTL_SEARCH = 180          # 3 minutos
        self.TTL_SESSION = 3600        # 1 hora
    
    # ==================== CACHE BÁSICO ====================
    
    async def set(self, key: str, value: Any, ttl: Optional[int] = None) -> bool:
        """Salvar no cache"""
        try:
            ttl = ttl or self.TTL_PET_DETAIL
            value_json = json.dumps(value, default=str)  # default=str para dates
            await self.redis.setex(key, ttl, value_json)
            return True
        except Exception as e:
            print(f"Redis SET error: {e}")
            return False
    
    async def get(self, key: str) -> Optional[Any]:
        """Buscar do cache"""
        try:
            value = await self.redis.get(key)
            if value:
                return json.loads(value)
            return None
        except Exception as e:
            print(f"Redis GET error: {e}")
            return None
    
    async def delete(self, key: str) -> bool:
        """Deletar do cache"""
        try:
            result = await self.redis.delete(key)
            return result > 0
        except Exception as e:
            print(f"Redis DELETE error: {e}")
            return False
    
    async def delete_pattern(self, pattern: str) -> int:
        """Deletar múltiplas chaves por padrão"""
        try:
            keys = await self.redis.keys(pattern)
            if keys:
                return await self.redis.delete(*keys)
            return 0
        except Exception as e:
            print(f"Redis DELETE PATTERN error: {e}")
            return 0
    
    # ==================== CACHE STRATEGIES ====================
    
    async def cache_aside(
        self,
        key: str,
        fetch_func,
        ttl: Optional[int] = None
    ) -> Any:
        """
        Cache-Aside Pattern (Lazy Loading)
        1. Tenta buscar do cache
        2. Se não encontrar, busca da fonte
        3. Armazena no cache
        4. Retorna o dado
        """
        # Tentar cache
        cached = await self.get(key)
        if cached:
            return cached
        
        # Buscar da fonte
        data = await fetch_func()
        
        # Armazenar no cache
        if data:
            await self.set(key, data, ttl)
        
        return data
    
    async def cache_through(self, key: str, value: Any, ttl: Optional[int] = None):
        """
        Write-Through Pattern
        Escreve no cache imediatamente
        """
        await self.set(key, value, ttl)
    
    async def invalidate_cache(self, *keys: str):
        """Invalidar múltiplas chaves"""
        for key in keys:
            await self.delete(key)
    
    async def invalidate_pet_cache(self, pet_id: int):
        """Invalidar todo cache relacionado a um pet"""
        patterns = [
            f"pet_detail:{pet_id}",
            f"pet_donations:{pet_id}",
            "homepage_data",
            "statistics"
        ]
        
        for pattern in patterns:
            await self.delete(pattern)
    
    # ==================== SESSÕES ====================
    
    async def create_session(
        self,
        session_id: str,
        user_data: dict,
        ttl: Optional[int] = None
    ):
        """Criar sessão de usuário"""
        ttl = ttl or self.TTL_SESSION
        await self.set(f"session:{session_id}", user_data, ttl)
    
    async def get_session(self, session_id: str) -> Optional[dict]:
        """Buscar sessão"""
        return await self.get(f"session:{session_id}")
    
    async def extend_session(self, session_id: str, ttl: Optional[int] = None):
        """Estender tempo de sessão"""
        ttl = ttl or self.TTL_SESSION
        await self.redis.expire(f"session:{session_id}", ttl)
    
    async def delete_session(self, session_id: str):
        """Deletar sessão (logout)"""
        await self.delete(f"session:{session_id}")
    
    # ==================== CONTADORES ====================
    
    async def increment_counter(self, key: str, amount: int = 1) -> int:
        """
        Incrementar contador
        Uso: visualizações de pet, tentativas de login, etc.
        """
        try:
            return await self.redis.incrby(key, amount)
        except Exception as e:
            print(f"Redis INCREMENT error: {e}")
            return 0
    
    async def increment_pet_views(self, pet_id: int) -> int:
        """Incrementar visualizações do pet"""
        key = f"pet_views:{pet_id}"
        count = await self.increment_counter(key)
        
        # Definir expiração de 24 horas se for novo
        if count == 1:
            await self.redis.expire(key, 86400)
        
        return count
    
    async def get_pet_views(self, pet_id: int) -> int:
        """Obter total de visualizações"""
        try:
            value = await self.redis.get(f"pet_views:{pet_id}")
            return int(value) if value else 0
        except:
            return 0
    
    async def get_trending_pets(self, limit: int = 10) -> List[dict]:
        """
        Pets em alta (mais visualizados nas últimas 24h)
        """
        try:
            # Buscar todas as chaves de visualização
            keys = await self.redis.keys("pet_views:*")
            
            trending = []
            for key in keys:
                pet_id = key.split(':')[1]
                views = await self.redis.get(key)
                trending.append({
                    "pet_id": int(pet_id),
                    "views": int(views)
                })
            
            # Ordenar por visualizações
            trending.sort(key=lambda x: x['views'], reverse=True)
            
            return trending[:limit]
        except Exception as e:
            print(f"Error getting trending pets: {e}")
            return []
    
    # ==================== RATE LIMITING ====================
    
    async def check_rate_limit(
        self,
        identifier: str,
        max_requests: int = 100,
        window: int = 60
    ) -> tuple[bool, int]:
        """
        Rate limiting usando sliding window
        Retorna (permitido: bool, tentativas_restantes: int)
        """
        key = f"rate_limit:{identifier}"
        
        try:
            current = await self.redis.get(key)
            
            if current is None:
                # Primeira requisição na janela
                await self.redis.setex(key, window, 1)
                return True, max_requests - 1
            
            current = int(current)
            
            if current >= max_requests:
                # Limite excedido
                ttl = await self.redis.ttl(key)
                return False, 0
            
            # Incrementar e retornar
            new_count = await self.redis.incr(key)
            return True, max_requests - new_count
            
        except Exception as e:
            print(f"Rate limit error: {e}")
            # Em caso de erro, permitir requisição
            return True, max_requests
    
    async def get_rate_limit_status(self, identifier: str) -> dict:
        """Status do rate limit para um identificador"""
        key = f"rate_limit:{identifier}"
        
        try:
            count = await self.redis.get(key)
            ttl = await self.redis.ttl(key)
            
            return {
                "requests_made": int(count) if count else 0,
                "reset_in_seconds": ttl if ttl > 0 else 0
            }
        except:
            return {"requests_made": 0, "reset_in_seconds": 0}
    
    # ==================== FILAS ====================
    
    async def push_to_queue(self, queue_name: str, item: dict):
        """Adicionar item à fila (FIFO)"""
        try:
            await self.redis.rpush(queue_name, json.dumps(item, default=str))
        except Exception as e:
            print(f"Queue push error: {e}")
    
    async def pop_from_queue(self, queue_name: str) -> Optional[dict]:
        """Remover item da fila"""
        try:
            item = await self.redis.lpop(queue_name)
            if item:
                return json.loads(item)
            return None
        except Exception as e:
            print(f"Queue pop error: {e}")
            return None
    
    async def queue_length(self, queue_name: str) -> int:
        """Tamanho da fila"""
        try:
            return await self.redis.llen(queue_name)
        except:
            return 0
    
    # Exemplo de uso: Fila de emails
    async def queue_email(self, email_data: dict):
        """Adicionar email à fila de envio"""
        await self.push_to_queue("email_queue", email_data)
    
    # ==================== LEADERBOARD ====================
    
    async def add_to_leaderboard(
        self,
        leaderboard_name: str,
        member: str,
        score: float
    ):
        """Adicionar/atualizar score no leaderboard (Sorted Set)"""
        try:
            await self.redis.zadd(leaderboard_name, {member: score})
        except Exception as e:
            print(f"Leaderboard add error: {e}")
    
    async def get_leaderboard(
        self,
        leaderboard_name: str,
        limit: int = 10,
        reverse: bool = True
    ) -> List[dict]:
        """Obter top do leaderboard"""
        try:
            if reverse:
                # Maiores scores primeiro
                results = await self.redis.zrevrange(
                    leaderboard_name, 0, limit - 1, withscores=True
                )
            else:
                # Menores scores primeiro
                results = await self.redis.zrange(
                    leaderboard_name, 0, limit - 1, withscores=True
                )
            
            return [
                {"member": member, "score": score}
                for member, score in results
            ]
        except Exception as e:
            print(f"Leaderboard get error: {e}")
            return []
    
    # Exemplo: Top doadores
    async def update_donor_leaderboard(self, user_email: str, amount: float):
        """Atualizar leaderboard de doadores"""
        await self.add_to_leaderboard("top_donors", user_email, amount)
    
    async def get_top_donors(self, limit: int = 10) -> List[dict]:
        """Top doadores"""
        return await self.get_leaderboard("top_donors", limit)
    
    # ==================== CACHE WARMING ====================
    
    async def warm_cache(self, mysql_db, mongo_db):
        """
        Pre-carregar cache com dados frequentemente acessados
        Executar no startup ou periodicamente
        """
        print("🔥 Aquecendo cache...")
        
        try:
            # Cache de estatísticas
            stats = await mysql_db.get_statistics()
            await self.set("statistics", stats, self.TTL_STATISTICS)
            
            # Cache de pets disponíveis
            pets = await mysql_db.get_pets(status="disponível", limit=20)
            await self.set("available_pets", pets, self.TTL_HOMEPAGE)
            
            print("✅ Cache aquecido com sucesso!")
        except Exception as e:
            print(f"❌ Erro ao aquecer cache: {e}")
    
    # ==================== HEALTH CHECK ====================
    
    async def health_check(self) -> bool:
        """Verificar conexão"""
        try:
            await self.redis.ping()
            return True
        except Exception as e:
            print(f"Redis health check failed: {e}")
            return False
    
    async def get_info(self) -> dict:
        """Informações do Redis"""
        try:
            info = await self.redis.info()
            return {
                "connected_clients": info.get("connected_clients", 0),
                "used_memory_human": info.get("used_memory_human", "0"),
                "total_commands_processed": info.get("total_commands_processed", 0),
                "keyspace_hits": info.get("keyspace_hits", 0),
                "keyspace_misses": info.get("keyspace_misses", 0)
            }
        except:
            return {}
    
    async def close(self):
        """Fechar conexão"""
        try:
            await self.redis.close()
        except:
            pass