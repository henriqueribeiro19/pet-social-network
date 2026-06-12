"""
MongoDB Service - Documentos Complexos
Uso estratégico de Embedding e Referencing conforme boas práticas

EMBEDDING (dados frequentemente acessados juntos):
- health_info: informações de saúde do pet
- medical_history: histórico médico completo
- gallery: fotos e mídias

REFERENCING (relacionamentos e logs):
- donation_logs: logs detalhados de doações
- adoption_logs: histórico de tentativas de adoção
- user_activity: atividades dos usuários
"""

from motor.motor_asyncio import AsyncIOMotorClient
from typing import Dict, Optional, List
from datetime import datetime
import os

class MongoDBService:
    def __init__(self):
        mongo_uri = os.getenv("MONGODB_URI", "mongodb://localhost:27017")
        self.client = AsyncIOMotorClient(mongo_uri)
        self.db = self.client.pet_social
        
        # Collections com propósitos específicos
        
        # EMBEDDING: Dados do pet que são sempre acessados juntos
        self.pet_details = self.db.pet_details  # Documentos ricos
        
        # REFERENCING: Logs e históricos separados
        self.donation_logs = self.db.donation_logs  # Logs de doações
        self.adoption_logs = self.db.adoption_logs  # Logs de adoções
        self.user_activity = self.db.user_activity  # Atividades dos usuários
    
    # ==================== PET DETAILS (EMBEDDING) ====================
    
    async def create_pet_details(self, pet_id: int, details: Dict) -> str:
        """
        Criar documento detalhado do pet (EMBEDDING)
        
        Estrutura:
        {
            pet_id: int (reference ao MySQL),
            health_info: {  // EMBEDDING
                vaccinated: bool,
                neutered: bool,
                special_needs: str,
                allergies: [str],
                medications: [str],
                weight: float,
                last_vet_visit: date
            },
            medical_history: [  // EMBEDDING (array pequeno, acessado junto)
                {
                    date: date,
                    procedure: str,
                    vet: str,
                    notes: str
                }
            ],
            gallery: [  // EMBEDDING (lista de imagens)
                {
                    url: str,
                    caption: str,
                    uploaded_at: date,
                    is_cover: bool
                }
            ],
            behavior_traits: {  // EMBEDDING
                energy_level: str,
                sociability: str,
                training_level: str,
                good_with_kids: bool,
                good_with_pets: bool
            },
            created_at: date,
            updated_at: date
        }
        
        Justificativa EMBEDDING:
        - health_info é sempre acessado com o pet
        - medical_history é limitado e consultado junto
        - gallery é pequeno (max 10 fotos) e exibido na página do pet
        - behavior_traits é estático e sempre exibido
        """
        
        document = {
            "pet_id": pet_id,
            "health_info": details.get("health_info", {}),
            "medical_history": details.get("medical_history", []),
            "gallery": details.get("gallery", []),
            "behavior_traits": details.get("behavior_traits", {}),
            "created_at": datetime.utcnow(),
            "updated_at": datetime.utcnow()
        }
        
        result = await self.pet_details.insert_one(document)
        
        # Criar índice por pet_id
        await self.pet_details.create_index("pet_id", unique=True)
        
        return str(result.inserted_id)
    
    async def get_pet_details(self, pet_id: int) -> Optional[Dict]:
        """Buscar detalhes completos do pet"""
        doc = await self.pet_details.find_one({"pet_id": pet_id})
        
        if doc:
            doc['_id'] = str(doc['_id'])
        
        return doc
    
    async def update_pet_details(self, pet_id: int, updates: Dict) -> bool:
        """Atualizar detalhes do pet"""
        updates['updated_at'] = datetime.utcnow()
        
        result = await self.pet_details.update_one(
            {"pet_id": pet_id},
            {"$set": updates}
        )
        
        return result.modified_count > 0
    
    async def add_medical_record(self, pet_id: int, record: Dict) -> bool:
        """
        Adicionar registro médico (EMBEDDING via $push)
        Ideal para arrays pequenos (<100 items)
        """
        record['date'] = datetime.utcnow()
        
        result = await self.pet_details.update_one(
            {"pet_id": pet_id},
            {
                "$push": {"medical_history": record},
                "$set": {"updated_at": datetime.utcnow()}
            }
        )
        
        return result.modified_count > 0
    
    async def add_photo(self, pet_id: int, photo: Dict) -> bool:
        """Adicionar foto à galeria (EMBEDDING via $push)"""
        photo['uploaded_at'] = datetime.utcnow()
        
        result = await self.pet_details.update_one(
            {"pet_id": pet_id},
            {
                "$push": {"gallery": photo},
                "$set": {"updated_at": datetime.utcnow()}
            }
        )
        
        return result.modified_count > 0
    
    async def delete_pet_details(self, pet_id: int) -> bool:
        """Deletar detalhes do pet"""
        result = await self.pet_details.delete_one({"pet_id": pet_id})
        return result.deleted_count > 0
    
    # ==================== DONATION LOGS (REFERENCING) ====================
    
    async def log_donation(self, donation_id: int, donation_data: Dict) -> str:
        """
        Log detalhado de doação (REFERENCING)
        
        Estrutura:
        {
            donation_id: int (reference ao MySQL),
            pet_id: int (reference),
            user_email: str (reference),
            amount: float,
            payment_method: str,
            transaction_id: str,
            ip_address: str,
            user_agent: str,
            metadata: {},
            created_at: date
        }
        
        Justificativa REFERENCING:
        - Muitas doações por pet (pode crescer indefinidamente)
        - Consultado separadamente em relatórios
        - Dados sensíveis que podem precisar de acesso restrito
        - Permite queries analíticas independentes
        """
        
        log = {
            "donation_id": donation_id,
            "pet_id": donation_data['pet_id'],
            "user_name": donation_data['user_name'],
            "user_email": donation_data['user_email'],
            "amount": donation_data['amount'],
            "message": donation_data.get('message', ''),
            "metadata": {
                "ip_address": "0.0.0.0",  # Adicionar real IP
                "user_agent": "browser",  # Adicionar real user agent
            },
            "created_at": datetime.utcnow()
        }
        
        result = await self.donation_logs.insert_one(log)
        
        # Índices para queries analíticas
        await self.donation_logs.create_index("pet_id")
        await self.donation_logs.create_index("user_email")
        await self.donation_logs.create_index("created_at")
        
        return str(result.inserted_id)
    
    async def get_donation_analytics(self, pet_id: int) -> Dict:
        """Analytics de doações (REFERENCING permite agregações complexas)"""
        pipeline = [
            {"$match": {"pet_id": pet_id}},
            {
                "$group": {
                    "_id": "$pet_id",
                    "total_amount": {"$sum": "$amount"},
                    "donation_count": {"$sum": 1},
                    "avg_donation": {"$avg": "$amount"},
                    "max_donation": {"$max": "$amount"},
                    "unique_donors": {"$addToSet": "$user_email"}
                }
            }
        ]
        
        result = await self.donation_logs.aggregate(pipeline).to_list(1)
        
        if result:
            data = result[0]
            data['unique_donor_count'] = len(data['unique_donors'])
            del data['unique_donors']
            return data
        
        return {}
    
    # ==================== ADOPTION LOGS (REFERENCING) ====================
    
    async def log_adoption(self, adoption_id: int, adoption_data: Dict) -> str:
        """
        Log detalhado de adoção (REFERENCING)
        
        Justificativa REFERENCING:
        - Histórico completo de tentativas
        - Pode haver múltiplas tentativas por pet
        - Dados sensíveis (telefone, endereço)
        - Workflow de aprovação separado
        """
        
        log = {
            "adoption_id": adoption_id,
            "pet_id": adoption_data['pet_id'],
            "user_name": adoption_data['user_name'],
            "user_email": adoption_data['user_email'],
            "phone": adoption_data['phone'],
            "message": adoption_data['message'],
            "status": "pending",
            "timeline": [
                {
                    "status": "pending",
                    "timestamp": datetime.utcnow(),
                    "note": "Solicitação recebida"
                }
            ],
            "created_at": datetime.utcnow()
        }
        
        result = await self.adoption_logs.insert_one(log)
        
        # Índices
        await self.adoption_logs.create_index("pet_id")
        await self.adoption_logs.create_index("user_email")
        await self.adoption_logs.create_index("status")
        
        return str(result.inserted_id)
    
    async def update_adoption_status(
        self,
        adoption_id: int,
        status: str,
        note: str
    ) -> bool:
        """Atualizar status da adoção com timeline"""
        
        timeline_entry = {
            "status": status,
            "timestamp": datetime.utcnow(),
            "note": note
        }
        
        result = await self.adoption_logs.update_one(
            {"adoption_id": adoption_id},
            {
                "$set": {"status": status},
                "$push": {"timeline": timeline_entry}
            }
        )
        
        return result.modified_count > 0
    
    # ==================== USER ACTIVITY (REFERENCING) ====================
    
    async def log_user_activity(
        self,
        user_email: str,
        activity_type: str,
        details: Dict
    ) -> str:
        """
        Log de atividades do usuário (REFERENCING)
        
        Exemplos:
        - viewed_pet
        - donated
        - requested_adoption
        - shared_pet
        - searched
        
        Justificativa REFERENCING:
        - Muitas atividades por usuário
        - Analytics e recomendações
        - Machine Learning futuro
        """
        
        activity = {
            "user_email": user_email,
            "activity_type": activity_type,
            "details": details,
            "timestamp": datetime.utcnow()
        }
        
        result = await self.user_activity.insert_one(activity)
        
        # Índices para analytics
        await self.user_activity.create_index("user_email")
        await self.user_activity.create_index("activity_type")
        await self.user_activity.create_index("timestamp")
        
        return str(result.inserted_id)
    
    async def get_user_activity_summary(self, user_email: str) -> Dict:
        """Resumo de atividades do usuário"""
        pipeline = [
            {"$match": {"user_email": user_email}},
            {
                "$group": {
                    "_id": "$activity_type",
                    "count": {"$sum": 1},
                    "last_activity": {"$max": "$timestamp"}
                }
            }
        ]
        
        result = await self.user_activity.aggregate(pipeline).to_list(100)
        
        return {item['_id']: {
            'count': item['count'],
            'last_activity': item['last_activity']
        } for item in result}
    
    # ==================== ANALYTICS QUERIES ====================
    
    async def get_popular_pets(self, limit: int = 10) -> List[Dict]:
        """
        Pets mais populares baseado em visualizações e doações
        (usando REFERENCING para agregações complexas)
        """
        pipeline = [
            {"$match": {"activity_type": "viewed_pet"}},
            {
                "$group": {
                    "_id": "$details.pet_id",
                    "view_count": {"$sum": 1},
                    "unique_viewers": {"$addToSet": "$user_email"}
                }
            },
            {"$sort": {"view_count": -1}},
            {"$limit": limit}
        ]
        
        result = await self.user_activity.aggregate(pipeline).to_list(limit)
        
        return [{
            "pet_id": item['_id'],
            "view_count": item['view_count'],
            "unique_viewers": len(item['unique_viewers'])
        } for item in result]
    
    async def get_donor_statistics(self, user_email: str) -> Dict:
        """Estatísticas de um doador"""
        pipeline = [
            {"$match": {"user_email": user_email}},
            {
                "$group": {
                    "_id": "$user_email",
                    "total_donated": {"$sum": "$amount"},
                    "donation_count": {"$sum": 1},
                    "pets_helped": {"$addToSet": "$pet_id"},
                    "first_donation": {"$min": "$created_at"},
                    "last_donation": {"$max": "$created_at"}
                }
            }
        ]
        
        result = await self.donation_logs.aggregate(pipeline).to_list(1)
        
        if result:
            data = result[0]
            data['unique_pets_helped'] = len(data['pets_helped'])
            del data['pets_helped']
            return data
        
        return {}
    
    # ==================== HEALTH CHECK ====================
    
    async def health_check(self) -> bool:
        """Verificar conexão"""
        try:
            await self.client.admin.command('ping')
            return True
        except Exception as e:
            print(f"MongoDB health check failed: {e}")
            return False
    
    async def close(self):
        """Fechar conexão"""
        self.client.close()