"""
Pet Social Network - Arquitetura Híbrida
MySQL (dados estruturados) + MongoDB (documentos complexos) + Redis (cache)
"""

from fastapi import FastAPI, HTTPException, Request
from fastapi.staticfiles import StaticFiles
from fastapi.templating import Jinja2Templates
from fastapi.responses import HTMLResponse
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel, EmailStr
from typing import Optional, List
from datetime import datetime
import uvicorn
# No topo do app.py, após os imports
from dotenv import load_dotenv
import os

# FORÇAR CARREGAMENTO DO .ENV
load_dotenv(override=True)

# Verificar se carregou
print("=" * 70)
print("🔍 VERIFICANDO VARIÁVEIS DE AMBIENTE:")
print(f"MYSQL_HOST: {os.getenv('MYSQL_HOST')}")
print(f"MYSQL_PORT: {os.getenv('MYSQL_PORT')}")
print(f"MYSQL_USER: {os.getenv('MYSQL_USER')}")
print(f"MYSQL_PASSWORD: {'***' if os.getenv('MYSQL_PASSWORD') else 'NÃO DEFINIDA'}")
print("=" * 70)


# Serviços
from services.mysql_service import MySQLService
from services.mongodb_service import MongoDBService
from services.redis_service import RedisService

# Inicializar FastAPI
app = FastAPI(
    title="Pet Social Network",
    description="Rede Social para Adoção de Pets - Arquitetura Híbrida 🐾",
    version="3.0.0"
)

# CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Templates
templates = Jinja2Templates(directory="templates")

# Inicializar serviços
mysql_db = MySQLService()
mongo_db = MongoDBService()
redis_cache = RedisService()

# ==================== MODELS ====================

class Pet(BaseModel):
    name: str
    age: int
    breed: str
    species: str = "Cachorro"
    description: str
    status: str = "disponível"
    health_info: Optional[dict] = None  # Embedding no MongoDB

class User(BaseModel):
    username: str
    email: EmailStr
    name: str
    phone: Optional[str] = None

class Donation(BaseModel):
    user_name: str
    user_email: EmailStr
    pet_id: int
    amount: float
    message: Optional[str] = ""

class Adoption(BaseModel):
    pet_id: int
    user_name: str
    user_email: EmailStr
    phone: str
    message: str

# ==================== FRONTEND ROUTES ====================

@app.get("/", response_class=HTMLResponse)
async def home(request: Request):
    """Página inicial"""
    try:
        # Tentar cache primeiro
        cached_data = await redis_cache.get("homepage_data")
        
        if cached_data:
            return templates.TemplateResponse("index.html", {
                "request": request,
                "pets": cached_data["pets"],
                "stats": cached_data["stats"]
            })
        
        # Buscar do MySQL
        pets = await mysql_db.get_pets(status="disponível", limit=6)
        stats = await mysql_db.get_statistics()
        
        # Enriquecer com dados do MongoDB (embedding)
        for pet in pets:
            mongo_data = await mongo_db.get_pet_details(pet["id"])
            if mongo_data:
                pet["health_info"] = mongo_data.get("health_info", {})
                pet["gallery"] = mongo_data.get("gallery", [])
        
        # Cachear por 2 minutos
        await redis_cache.set("homepage_data", {
            "pets": pets,
            "stats": stats
        }, ttl=120)
        
        return templates.TemplateResponse("index.html", {
            "request": request,
            "pets": pets,
            "stats": stats
        })
    except Exception as e:
        print(f"Erro na home: {e}")
        return templates.TemplateResponse("index.html", {
            "request": request,
            "pets": [],
            "stats": {"total_pets": 0, "total_donations": 0, "adopted_pets": 0}
        })

@app.get("/pets", response_class=HTMLResponse)
async def pets_page(request: Request):
    """Página de listagem de pets"""
    pets = await mysql_db.get_pets()
    
    # Enriquecer com MongoDB
    for pet in pets:
        mongo_data = await mongo_db.get_pet_details(pet["id"])
        if mongo_data:
            pet["gallery"] = mongo_data.get("gallery", [])
    
    return templates.TemplateResponse("pets.html", {
        "request": request,
        "pets": pets
    })

@app.get("/pet/{pet_id}", response_class=HTMLResponse)
async def pet_detail(request: Request, pet_id: int):
    """Página de detalhes do pet"""
    
    # Tentar cache
    cache_key = f"pet_detail:{pet_id}"
    cached = await redis_cache.get(cache_key)
    
    if cached:
        return templates.TemplateResponse("pet_detail.html", cached)
    
    # MySQL - dados principais
    pet = await mysql_db.get_pet(pet_id)
    if not pet:
        raise HTTPException(status_code=404, detail="Pet não encontrado")
    
    # MongoDB - dados complementares (embedding)
    mongo_data = await mongo_db.get_pet_details(pet_id)
    if mongo_data:
        pet["health_info"] = mongo_data.get("health_info", {})
        pet["gallery"] = mongo_data.get("gallery", [])
        pet["medical_history"] = mongo_data.get("medical_history", [])
    
    # MySQL - doações e adoções
    donations = await mysql_db.get_pet_donations(pet_id)
    total_donated = sum(d.get('amount', 0) for d in donations)
    
    data = {
        "request": request,
        "pet": pet,
        "donations": donations,
        "total_donated": total_donated
    }
    
    # Cachear por 5 minutos
    await redis_cache.set(cache_key, data, ttl=300)
    
    return templates.TemplateResponse("pet_detail.html", data)

@app.get("/admin", response_class=HTMLResponse)
async def admin_page(request: Request):
    """Página administrativa"""
    pets = await mysql_db.get_pets()
    donations = await mysql_db.get_all_donations()
    adoptions = await mysql_db.get_all_adoptions()
    stats = await mysql_db.get_statistics()
    
    return templates.TemplateResponse("admin.html", {
        "request": request,
        "pets": pets,
        "donations": donations,
        "adoptions": adoptions,
        "stats": stats
    })

# ==================== API ENDPOINTS - PETS ====================

@app.get("/api/pets")
async def api_get_pets(
    status: Optional[str] = None,
    species: Optional[str] = None,
    limit: Optional[int] = 100
):
    """Listar pets"""
    try:
        pets = await mysql_db.get_pets(status=status, species=species, limit=limit)
        return {"success": True, "count": len(pets), "pets": pets}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.get("/api/pets/{pet_id}")
async def api_get_pet(pet_id: int):
    """Buscar pet específico com dados do MongoDB"""
    
    # MySQL
    pet = await mysql_db.get_pet(pet_id)
    if not pet:
        raise HTTPException(status_code=404, detail="Pet não encontrado")
    
    # MongoDB - enriquecer
    mongo_data = await mongo_db.get_pet_details(pet_id)
    if mongo_data:
        pet["health_info"] = mongo_data.get("health_info", {})
        pet["gallery"] = mongo_data.get("gallery", [])
        pet["medical_history"] = mongo_data.get("medical_history", [])
    
    return {"success": True, "pet": pet}

@app.post("/api/pets")
async def api_create_pet(pet: Pet):
    """Criar novo pet"""
    try:
        # MySQL - dados principais
        pet_data = pet.dict(exclude={"health_info"})
        pet_id = await mysql_db.create_pet(pet_data)
        
        # MongoDB - dados complementares (embedding)
        if pet.health_info:
            await mongo_db.create_pet_details(pet_id, {
                "pet_id": pet_id,
                "health_info": pet.health_info,
                "gallery": [],
                "medical_history": [],
                "created_at": datetime.utcnow()
            })
        
        # Limpar cache
        await redis_cache.delete("homepage_data")
        
        return {
            "success": True,
            "pet_id": pet_id,
            "message": "Pet cadastrado com sucesso!"
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.put("/api/pets/{pet_id}")
async def api_update_pet(pet_id: int, pet: Pet):
    """Atualizar pet"""
    try:
        # MySQL
        pet_data = pet.dict(exclude={"health_info"})
        updated = await mysql_db.update_pet(pet_id, pet_data)
        
        if not updated:
            raise HTTPException(status_code=404, detail="Pet não encontrado")
        
        # MongoDB - atualizar health_info
        if pet.health_info:
            await mongo_db.update_pet_details(pet_id, {"health_info": pet.health_info})
        
        # Limpar cache
        await redis_cache.delete(f"pet_detail:{pet_id}")
        await redis_cache.delete("homepage_data")
        
        return {"success": True, "message": "Pet atualizado!"}
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.delete("/api/pets/{pet_id}")
async def api_delete_pet(pet_id: int):
    """Deletar pet"""
    try:
        # MySQL
        deleted = await mysql_db.delete_pet(pet_id)
        if not deleted:
            raise HTTPException(status_code=404, detail="Pet não encontrado")
        
        # MongoDB
        await mongo_db.delete_pet_details(pet_id)
        
        # Limpar cache
        await redis_cache.delete(f"pet_detail:{pet_id}")
        await redis_cache.delete("homepage_data")
        
        return {"success": True, "message": "Pet removido!"}
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

# ==================== API ENDPOINTS - DONATIONS ====================

@app.post("/api/donations")
async def api_create_donation(donation: Donation):
    """Registrar doação"""
    try:
        # Verificar se pet existe
        pet = await mysql_db.get_pet(donation.pet_id)
        if not pet:
            raise HTTPException(status_code=404, detail="Pet não encontrado")
        
        # MySQL - transação
        donation_id = await mysql_db.create_donation(donation.dict())
        
        # MongoDB - log detalhado (embedding)
        await mongo_db.log_donation(donation_id, donation.dict())
        
        # Limpar cache
        await redis_cache.delete(f"pet_donations:{donation.pet_id}")
        await redis_cache.delete(f"pet_detail:{donation.pet_id}")
        
        return {
            "success": True,
            "donation_id": donation_id,
            "message": "Doação registrada com sucesso! 💚"
        }
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.get("/api/donations/pet/{pet_id}")
async def api_get_pet_donations(pet_id: int):
    """Doações de um pet"""
    try:
        # Tentar cache
        cache_key = f"pet_donations:{pet_id}"
        cached = await redis_cache.get(cache_key)
        if cached:
            return cached
        
        donations = await mysql_db.get_pet_donations(pet_id)
        total = sum(d.get('amount', 0) for d in donations)
        
        result = {
            "success": True,
            "pet_id": pet_id,
            "total_amount": total,
            "count": len(donations),
            "donations": donations
        }
        
        # Cachear por 5 minutos
        await redis_cache.set(cache_key, result, ttl=300)
        
        return result
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.get("/api/donations")
async def api_get_all_donations():
    """Todas as doações"""
    try:
        donations = await mysql_db.get_all_donations()
        total = sum(d.get('amount', 0) for d in donations)
        
        return {
            "success": True,
            "total_amount": total,
            "count": len(donations),
            "donations": donations
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

# ==================== API ENDPOINTS - ADOPTIONS ====================

@app.post("/api/adoptions")
async def api_create_adoption(adoption: Adoption):
    """Registrar interesse de adoção"""
    try:
        pet = await mysql_db.get_pet(adoption.pet_id)
        if not pet:
            raise HTTPException(status_code=404, detail="Pet não encontrado")
        
        # MySQL
        adoption_id = await mysql_db.create_adoption(adoption.dict())
        
        # Atualizar status
        await mysql_db.update_pet(adoption.pet_id, {"status": "em processo de adoção"})
        
        # MongoDB - histórico detalhado
        await mongo_db.log_adoption(adoption_id, adoption.dict())
        
        # Limpar cache
        await redis_cache.delete(f"pet_detail:{adoption.pet_id}")
        
        return {
            "success": True,
            "adoption_id": adoption_id,
            "message": "Solicitação enviada! Entraremos em contato. 🏠"
        }
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.get("/api/adoptions")
async def api_get_adoptions():
    """Todas as solicitações de adoção"""
    try:
        adoptions = await mysql_db.get_all_adoptions()
        return {
            "success": True,
            "count": len(adoptions),
            "adoptions": adoptions
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

# ==================== API ENDPOINTS - STATISTICS ====================

@app.get("/api/statistics")
async def api_get_statistics():
    """Estatísticas gerais"""
    try:
        # Tentar cache
        cached = await redis_cache.get("statistics")
        if cached:
            return cached
        
        stats = await mysql_db.get_statistics()
        
        result = {
            "success": True,
            "statistics": stats
        }
        
        # Cachear por 1 minuto
        await redis_cache.set("statistics", result, ttl=60)
        
        return result
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

# ==================== HEALTH CHECK ====================

@app.get("/api/health")
async def health_check():
    """Health check de todos os serviços"""
    mysql_ok = await mysql_db.health_check()
    mongo_ok = await mongo_db.health_check()
    redis_ok = await redis_cache.health_check()
    
    return {
        "status": "healthy" if all([mysql_ok, mongo_ok, redis_ok]) else "degraded",
        "services": {
            "mysql": mysql_ok,
            "mongodb": mongo_ok,
            "redis": redis_ok
        },
        "architecture": "hybrid",
        "databases": {
            "mysql": "Dados estruturados (CRUD principal)",
            "mongodb": "Documentos complexos (embedding + referencing)",
            "redis": "Cache inteligente"
        }
    }

# ==================== STARTUP ====================

@app.on_event("startup")
async def startup_event():
    """Inicialização"""
    print("=" * 70)
    print("🐾 PET SOCIAL NETWORK - Arquitetura Híbrida")
    print("=" * 70)
    
    # Verificar conexões
    mysql_ok = await mysql_db.health_check()
    mongo_ok = await mongo_db.health_check()
    redis_ok = await redis_cache.health_check()
    
    print(f"🔷 MySQL: {'✅ Connected' if mysql_ok else '❌ Error'}")
    print(f"🍃 MongoDB: {'✅ Connected' if mongo_ok else '❌ Error'}")
    print(f"⚡ Redis: {'✅ Connected' if redis_ok else '❌ Error'}")
    print("=" * 70)
    print("📊 Arquitetura:")
    print("   • MySQL → Dados estruturados (pets, users, donations, adoptions)")
    print("   • MongoDB → Documentos complexos (health_info, gallery, logs)")
    print("   • Redis → Cache inteligente (performance)")
    print("=" * 70)
    print("🌐 Frontend: http://localhost:8000")
    print("📚 API Docs: http://localhost:8000/docs")
    print("👨‍💼 Admin: http://localhost:8000/admin")
    print("=" * 70)

@app.on_event("shutdown")
async def shutdown_event():
    """Encerramento"""
    await mysql_db.close()
    await mongo_db.close()
    await redis_cache.close()
    print("👋 Pet Social Network encerrado!")

if __name__ == "__main__":
    uvicorn.run(
        "app:app",
        host="0.0.0.0",
        port=8000,
        reload=True,
        log_level="info"
    )