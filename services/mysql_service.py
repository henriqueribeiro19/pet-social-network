"""
MySQL Service - Dados Estruturados
CRUD principal: Pets, Users, Donations, Adoptions
"""

import aiomysql
import os
from typing import List, Dict, Optional
from datetime import datetime

class MySQLService:
    def __init__(self):
        self.pool = None
        
    async def get_pool(self):
        """Criar pool de conexões"""
        if self.pool is None:
            self.pool = await aiomysql.create_pool(
                host=os.getenv("MYSQL_HOST", "localhost"),
                port=int(os.getenv("MYSQL_PORT", "3306")),
                user=os.getenv("MYSQL_USER", "root"),
                password=os.getenv("MYSQL_PASSWORD", ""),
                db=os.getenv("MYSQL_DATABASE", "pet_social"),
                autocommit=True,
                minsize=1,
                maxsize=10
            )
        return self.pool
    
    async def init_database(self):
        """Criar tabelas se não existirem"""
        pool = await self.get_pool()
        
        async with pool.acquire() as conn:
            async with conn.cursor() as cursor:
                
                # Tabela de Usuários
                await cursor.execute("""
                    CREATE TABLE IF NOT EXISTS users (
                        id INT AUTO_INCREMENT PRIMARY KEY,
                        username VARCHAR(100) UNIQUE NOT NULL,
                        email VARCHAR(255) UNIQUE NOT NULL,
                        name VARCHAR(255) NOT NULL,
                        phone VARCHAR(20),
                        created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                        updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
                        INDEX idx_email (email),
                        INDEX idx_username (username)
                    ) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci
                """)
                
                # Tabela de Pets (dados estruturados principais)
                await cursor.execute("""
                    CREATE TABLE IF NOT EXISTS pets (
                        id INT AUTO_INCREMENT PRIMARY KEY,
                        name VARCHAR(100) NOT NULL,
                        age INT NOT NULL,
                        breed VARCHAR(100) NOT NULL,
                        species VARCHAR(50) NOT NULL DEFAULT 'Cachorro',
                        description TEXT NOT NULL,
                        status ENUM('disponível', 'em processo de adoção', 'adotado') 
                            DEFAULT 'disponível',
                        created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                        updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
                        INDEX idx_status (status),
                        INDEX idx_species (species),
                        INDEX idx_name (name),
                        FULLTEXT idx_fulltext (name, breed, description)
                    ) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci
                """)
                
                # Tabela de Doações (transações financeiras)
                await cursor.execute("""
                    CREATE TABLE IF NOT EXISTS donations (
                        id INT AUTO_INCREMENT PRIMARY KEY,
                        pet_id INT NOT NULL,
                        user_name VARCHAR(255) NOT NULL,
                        user_email VARCHAR(255) NOT NULL,
                        amount DECIMAL(10, 2) NOT NULL,
                        message TEXT,
                        created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                        FOREIGN KEY (pet_id) REFERENCES pets(id) ON DELETE CASCADE,
                        INDEX idx_pet_id (pet_id),
                        INDEX idx_user_email (user_email),
                        INDEX idx_created_at (created_at)
                    ) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci
                """)
                
                # Tabela de Adoções (solicitações)
                await cursor.execute("""
                    CREATE TABLE IF NOT EXISTS adoptions (
                        id INT AUTO_INCREMENT PRIMARY KEY,
                        pet_id INT NOT NULL,
                        user_name VARCHAR(255) NOT NULL,
                        user_email VARCHAR(255) NOT NULL,
                        phone VARCHAR(20) NOT NULL,
                        message TEXT NOT NULL,
                        status ENUM('pendente', 'em análise', 'aprovada', 'rejeitada') 
                            DEFAULT 'pendente',
                        created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                        updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
                        FOREIGN KEY (pet_id) REFERENCES pets(id) ON DELETE CASCADE,
                        INDEX idx_pet_id (pet_id),
                        INDEX idx_status (status),
                        INDEX idx_user_email (user_email)
                    ) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci
                """)
                
                print("✅ Tabelas MySQL criadas/verificadas com sucesso!")
    
    # ==================== PETS ====================
    
    async def create_pet(self, pet_data: Dict) -> int:
        """Criar pet"""
        pool = await self.get_pool()
        
        async with pool.acquire() as conn:
            async with conn.cursor() as cursor:
                await cursor.execute("""
                    INSERT INTO pets (name, age, breed, species, description, status)
                    VALUES (%s, %s, %s, %s, %s, %s)
                """, (
                    pet_data['name'],
                    pet_data['age'],
                    pet_data['breed'],
                    pet_data.get('species', 'Cachorro'),
                    pet_data['description'],
                    pet_data.get('status', 'disponível')
                ))
                
                return cursor.lastrowid
    
    async def get_pet(self, pet_id: int) -> Optional[Dict]:
        """Buscar pet por ID"""
        pool = await self.get_pool()
        
        async with pool.acquire() as conn:
            async with conn.cursor(aiomysql.DictCursor) as cursor:
                await cursor.execute("""
                    SELECT * FROM pets WHERE id = %s
                """, (pet_id,))
                
                return await cursor.fetchone()
    
    async def get_pets(
        self,
        status: Optional[str] = None,
        species: Optional[str] = None,
        limit: int = 100
    ) -> List[Dict]:
        """Listar pets com filtros"""
        pool = await self.get_pool()
        
        query = "SELECT * FROM pets WHERE 1=1"
        params = []
        
        if status:
            query += " AND status = %s"
            params.append(status)
        
        if species:
            query += " AND species = %s"
            params.append(species)
        
        query += " ORDER BY created_at DESC LIMIT %s"
        params.append(limit)
        
        async with pool.acquire() as conn:
            async with conn.cursor(aiomysql.DictCursor) as cursor:
                await cursor.execute(query, params)
                return await cursor.fetchall()
    
    async def update_pet(self, pet_id: int, pet_data: Dict) -> bool:
        """Atualizar pet"""
        pool = await self.get_pool()
        
        # Construir query dinamicamente
        fields = []
        values = []
        
        for key, value in pet_data.items():
            if key not in ['id', 'created_at', 'updated_at']:
                fields.append(f"{key} = %s")
                values.append(value)
        
        if not fields:
            return False
        
        values.append(pet_id)
        
        async with pool.acquire() as conn:
            async with conn.cursor() as cursor:
                await cursor.execute(f"""
                    UPDATE pets SET {', '.join(fields)} WHERE id = %s
                """, values)
                
                return cursor.rowcount > 0
    
    async def delete_pet(self, pet_id: int) -> bool:
        """Deletar pet"""
        pool = await self.get_pool()
        
        async with pool.acquire() as conn:
            async with conn.cursor() as cursor:
                await cursor.execute("DELETE FROM pets WHERE id = %s", (pet_id,))
                return cursor.rowcount > 0
    
    async def search_pets(self, search_term: str) -> List[Dict]:
        """Buscar pets por texto (FULLTEXT)"""
        pool = await self.get_pool()
        
        async with pool.acquire() as conn:
            async with conn.cursor(aiomysql.DictCursor) as cursor:
                await cursor.execute("""
                    SELECT * FROM pets 
                    WHERE MATCH(name, breed, description) AGAINST(%s IN NATURAL LANGUAGE MODE)
                    LIMIT 50
                """, (search_term,))
                
                return await cursor.fetchall()
    
    # ==================== DONATIONS ====================
    
    async def create_donation(self, donation_data: Dict) -> int:
        """Criar doação"""
        pool = await self.get_pool()
        
        async with pool.acquire() as conn:
            async with conn.cursor() as cursor:
                await cursor.execute("""
                    INSERT INTO donations (pet_id, user_name, user_email, amount, message)
                    VALUES (%s, %s, %s, %s, %s)
                """, (
                    donation_data['pet_id'],
                    donation_data['user_name'],
                    donation_data['user_email'],
                    donation_data['amount'],
                    donation_data.get('message', '')
                ))
                
                return cursor.lastrowid
    
    async def get_pet_donations(self, pet_id: int) -> List[Dict]:
        """Doações de um pet"""
        pool = await self.get_pool()
        
        async with pool.acquire() as conn:
            async with conn.cursor(aiomysql.DictCursor) as cursor:
                await cursor.execute("""
                    SELECT * FROM donations 
                    WHERE pet_id = %s 
                    ORDER BY created_at DESC
                """, (pet_id,))
                
                return await cursor.fetchall()
    
    async def get_all_donations(self) -> List[Dict]:
        """Todas as doações"""
        pool = await self.get_pool()
        
        async with pool.acquire() as conn:
            async with conn.cursor(aiomysql.DictCursor) as cursor:
                await cursor.execute("""
                    SELECT d.*, p.name as pet_name 
                    FROM donations d
                    LEFT JOIN pets p ON d.pet_id = p.id
                    ORDER BY d.created_at DESC 
                    LIMIT 100
                """)
                
                return await cursor.fetchall()
    
    # ==================== ADOPTIONS ====================
    
    async def create_adoption(self, adoption_data: Dict) -> int:
        """Criar solicitação de adoção"""
        pool = await self.get_pool()
        
        async with pool.acquire() as conn:
            async with conn.cursor() as cursor:
                await cursor.execute("""
                    INSERT INTO adoptions (pet_id, user_name, user_email, phone, message)
                    VALUES (%s, %s, %s, %s, %s)
                """, (
                    adoption_data['pet_id'],
                    adoption_data['user_name'],
                    adoption_data['user_email'],
                    adoption_data['phone'],
                    adoption_data['message']
                ))
                
                return cursor.lastrowid
    
    async def get_all_adoptions(self) -> List[Dict]:
        """Todas as solicitações de adoção"""
        pool = await self.get_pool()
        
        async with pool.acquire() as conn:
            async with conn.cursor(aiomysql.DictCursor) as cursor:
                await cursor.execute("""
                    SELECT a.*, p.name as pet_name, p.species 
                    FROM adoptions a
                    LEFT JOIN pets p ON a.pet_id = p.id
                    ORDER BY a.created_at DESC 
                    LIMIT 100
                """)
                
                return await cursor.fetchall()
    
    # ==================== STATISTICS ====================
    
    async def get_statistics(self) -> Dict:
        """Estatísticas gerais"""
        pool = await self.get_pool()
        
        async with pool.acquire() as conn:
            async with conn.cursor(aiomysql.DictCursor) as cursor:
                
                # Total de pets
                await cursor.execute("SELECT COUNT(*) as total FROM pets")
                total_pets = (await cursor.fetchone())['total']
                
                # Pets disponíveis
                await cursor.execute(
                    "SELECT COUNT(*) as total FROM pets WHERE status = 'disponível'"
                )
                available_pets = (await cursor.fetchone())['total']
                
                # Pets adotados
                await cursor.execute(
                    "SELECT COUNT(*) as total FROM pets WHERE status = 'adotado'"
                )
                adopted_pets = (await cursor.fetchone())['total']
                
                # Total doações
                await cursor.execute("""
                    SELECT 
                        COUNT(*) as count,
                        COALESCE(SUM(amount), 0) as total,
                        COALESCE(AVG(amount), 0) as average
                    FROM donations
                """)
                donation_stats = await cursor.fetchone()
                
                # Solicitações pendentes
                await cursor.execute(
                    "SELECT COUNT(*) as total FROM adoptions WHERE status = 'pendente'"
                )
                pending_adoptions = (await cursor.fetchone())['total']
                
                return {
                    "total_pets": total_pets,
                    "available_pets": available_pets,
                    "adopted_pets": adopted_pets,
                    "pets_in_process": total_pets - available_pets - adopted_pets,
                    "total_donations": donation_stats['count'],
                    "total_amount": float(donation_stats['total']),
                    "avg_donation": float(donation_stats['average']),
                    "pending_adoptions": pending_adoptions
                }
    
    # ==================== HEALTH CHECK ====================
    
    async def health_check(self) -> bool:
        """Verificar conexão"""
        try:
            pool = await self.get_pool()
            async with pool.acquire() as conn:
                async with conn.cursor() as cursor:
                    await cursor.execute("SELECT 1")
                    await cursor.fetchone()
            
            # Inicializar tabelas
            await self.init_database()
            
            return True
        except Exception as e:
            print(f"MySQL health check failed: {e}")
            return False
    
    async def close(self):
        """Fechar pool de conexões"""
        if self.pool:
            self.pool.close()
            await self.pool.wait_closed()