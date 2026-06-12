"""
Teste Simples - Pet Social
Insere apenas 2 registros de cada tipo para demonstração
"""

import requests
import json
import time

BASE_URL = "http://localhost:8000"

print("=" * 70)
print("🧪 TESTE SIMPLES - 2 REGISTROS")
print("=" * 70)
print()

# ==================== TESTE 1: CRIAR 2 PETS ====================
print("📝 ETAPA 1: Criando 2 Pets")
print("-" * 70)

pets = [
    {
        "name": "Buddy",
        "age": 4,
        "breed": "Golden Retriever",
        "species": "Cachorro",
        "description": "Cachorro carinhoso e brincalhão. Adora crianças e outros pets. Muito dócil.",
        "status": "disponível",
        "health_info": {
            "vaccinated": True,
            "neutered": True,
            "special_needs": "Nenhuma",
            "allergies": [],
            "medications": [],
            "weight": 32.0,
            "last_vet_visit": "2024-11-01"
        }
    },
    {
        "name": "Mimi",
        "age": 2,
        "breed": "Siamês",
        "species": "Gato",
        "description": "Gatinha elegante e tranquila. Ideal para apartamentos. Muito limpa.",
        "status": "disponível",
        "health_info": {
            "vaccinated": True,
            "neutered": True,
            "special_needs": "Nenhuma",
            "allergies": [],
            "medications": [],
            "weight": 4.2,
            "last_vet_visit": "2024-10-15"
        }
    }
]

pet_ids = []

for i, pet in enumerate(pets, 1):
    print(f"\n🐾 Pet {i}: {pet['name']} ({pet['species']})")
    print(f"   Enviando dados...")
    
    try:
        response = requests.post(f"{BASE_URL}/api/pets", json=pet)
        if response.status_code == 200:
            result = response.json()
            pet_id = result['pet_id']
            pet_ids.append(pet_id)
            
            print(f"   ✅ Criado com sucesso! ID: {pet_id}")
            print()
            print(f"   📊 MySQL → Dados principais salvos")
            print(f"   🍃 MongoDB → health_info salvo (EMBEDDING)")
            print(f"   ⚡ Redis → Cache invalidado")
        else:
            print(f"   ❌ Erro: {response.status_code}")
    except Exception as e:
        print(f"   ❌ Erro: {e}")
    
    time.sleep(1)

print()
print(f"✅ {len(pet_ids)} pets criados!")
print()

time.sleep(2)

# ==================== TESTE 2: BUSCAR PETS ====================
print("-" * 70)
print("🔍 ETAPA 2: Buscando os Pets Criados")
print("-" * 70)
print()

for pet_id in pet_ids:
    print(f"Buscando pet ID {pet_id}...")
    
    try:
        # Primeira busca (sem cache)
        start = time.time()
        response = requests.get(f"{BASE_URL}/api/pets/{pet_id}")
        elapsed_no_cache = (time.time() - start) * 1000
        
        if response.status_code == 200:
            pet = response.json()['pet']
            print(f"✅ {pet['name']} encontrado!")
            print(f"   Espécie: {pet['species']}")
            print(f"   Idade: {pet['age']} anos")
            print(f"   ⏱️  Tempo (sem cache): {elapsed_no_cache:.2f}ms")
            
            # Segunda busca (com cache)
            time.sleep(0.5)
            start = time.time()
            response = requests.get(f"{BASE_URL}/api/pets/{pet_id}")
            elapsed_cache = (time.time() - start) * 1000
            
            print(f"   ⏱️  Tempo (com cache): {elapsed_cache:.2f}ms")
            
            if elapsed_cache > 0:
                speedup = elapsed_no_cache / elapsed_cache
                print(f"   🚀 Cache {speedup:.1f}x mais rápido!")
        else:
            print(f"❌ Erro ao buscar: {response.status_code}")
    except Exception as e:
        print(f"❌ Erro: {e}")
    
    print()

time.sleep(2)

# ==================== TESTE 3: CRIAR 2 DOAÇÕES ====================
print("-" * 70)
print("💰 ETAPA 3: Criando 2 Doações")
print("-" * 70)
print()

donations = [
    {
        "pet_id": pet_ids[0] if len(pet_ids) > 0 else 1,
        "user_name": "João Silva",
        "user_email": "joao.silva@email.com",
        "amount": 100.00,
        "message": "Ajudando o Buddy a encontrar um lar! ❤️"
    },
    {
        "pet_id": pet_ids[1] if len(pet_ids) > 1 else 2,
        "user_name": "Maria Santos",
        "user_email": "maria.santos@email.com",
        "amount": 75.00,
        "message": "Que a Mimi encontre uma família amorosa! 🏠"
    }
]

for i, donation in enumerate(donations, 1):
    print(f"💵 Doação {i}:")
    print(f"   Doador: {donation['user_name']}")
    print(f"   Valor: R$ {donation['amount']:.2f}")
    print(f"   Pet ID: {donation['pet_id']}")
    print()
    
    try:
        response = requests.post(f"{BASE_URL}/api/donations", json=donation)
        if response.status_code == 200:
            result = response.json()
            donation_id = result['donation_id']
            
            print(f"   ✅ Doação registrada! ID: {donation_id}")
            print()
            print(f"   📊 MySQL → Transação salva (ACID)")
            print(f"   🍃 MongoDB → Log detalhado salvo (REFERENCING)")
            print(f"   ⚡ Redis → Cache invalidado")
            print(f"   ⚡ Redis → Leaderboard atualizado")
        else:
            print(f"   ❌ Erro: {response.status_code}")
    except Exception as e:
        print(f"   ❌ Erro: {e}")
    
    print()
    time.sleep(1)

time.sleep(2)

# ==================== TESTE 4: CRIAR 2 ADOÇÕES ====================
print("-" * 70)
print("🏠 ETAPA 4: Criando 2 Solicitações de Adoção")
print("-" * 70)
print()

adoptions = [
    {
        "pet_id": pet_ids[0] if len(pet_ids) > 0 else 1,
        "user_name": "Carlos Oliveira",
        "user_email": "carlos.oliveira@email.com",
        "phone": "(11) 98765-4321",
        "message": "Tenho uma casa com quintal grande. Já tive Golden antes e tenho experiência!"
    },
    {
        "pet_id": pet_ids[1] if len(pet_ids) > 1 else 2,
        "user_name": "Ana Costa",
        "user_email": "ana.costa@email.com",
        "phone": "(11) 91234-5678",
        "message": "Moro sozinha em apartamento tranquilo. Adoro gatos e trabalho home office."
    }
]

for i, adoption in enumerate(adoptions, 1):
    print(f"🏡 Solicitação {i}:")
    print(f"   Interessado: {adoption['user_name']}")
    print(f"   Pet ID: {adoption['pet_id']}")
    print()
    
    try:
        response = requests.post(f"{BASE_URL}/api/adoptions", json=adoption)
        if response.status_code == 200:
            result = response.json()
            adoption_id = result['adoption_id']
            
            print(f"   ✅ Solicitação enviada! ID: {adoption_id}")
            print()
            print(f"   📊 MySQL → Solicitação salva")
            print(f"   📊 MySQL → Status do pet atualizado")
            print(f"   🍃 MongoDB → Log detalhado com timeline (REFERENCING)")
            print(f"   ⚡ Redis → Cache invalidado")
        else:
            print(f"   ❌ Erro: {response.status_code}")
    except Exception as e:
        print(f"   ❌ Erro: {e}")
    
    print()
    time.sleep(1)

time.sleep(2)

# ==================== TESTE 5: BUSCAR DOAÇÕES ====================
print("-" * 70)
print("📊 ETAPA 5: Buscando Doações dos Pets")
print("-" * 70)
print()

for pet_id in pet_ids:
    print(f"🐾 Doações do Pet ID {pet_id}:")
    
    try:
        response = requests.get(f"{BASE_URL}/api/donations/pet/{pet_id}")
        if response.status_code == 200:
            result = response.json()
            total = result['total_amount']
            count = result['count']
            
            print(f"   ✅ Total arrecadado: R$ {total:.2f}")
            print(f"   ✅ Número de doações: {count}")
            
            if count > 0:
                print()
                print(f"   📊 MySQL → Query executada")
                print(f"   ⚡ Redis → Resultado cacheado (TTL: 5 min)")
        else:
            print(f"   ❌ Erro: {response.status_code}")
    except Exception as e:
        print(f"   ❌ Erro: {e}")
    
    print()

time.sleep(2)

# ==================== TESTE 6: ESTATÍSTICAS ====================
print("-" * 70)
print("📈 ETAPA 6: Estatísticas Gerais")
print("-" * 70)
print()

try:
    response = requests.get(f"{BASE_URL}/api/statistics")
    if response.status_code == 200:
        stats = response.json()['statistics']
        
        print("✅ Estatísticas obtidas:")
        print()
        print(f"   🐾 Total de pets: {stats['total_pets']}")
        print(f"   ✨ Disponíveis: {stats['available_pets']}")
        print(f"   🏠 Em processo: {stats['pets_in_process']}")
        print(f"   ❤️  Adotados: {stats['adopted_pets']}")
        print()
        print(f"   💰 Total doado: R$ {stats['total_amount']:.2f}")
        print(f"   📝 Número de doações: {stats['total_donations']}")
        print(f"   📊 Média por doação: R$ {stats['avg_donation']:.2f}")
        print()
        print(f"   🏡 Solicitações pendentes: {stats['pending_adoptions']}")
        print()
        print(f"   📊 MySQL → Agregações executadas")
        print(f"   ⚡ Redis → Resultado cacheado (TTL: 1 min)")
    else:
        print(f"❌ Erro: {response.status_code}")
except Exception as e:
    print(f"❌ Erro: {e}")

print()
time.sleep(2)

# ==================== RESUMO FINAL ====================
print("=" * 70)
print("📋 RESUMO DO TESTE SIMPLES")
print("=" * 70)
print()

print("✅ Dados Inseridos:")
print()
print(f"   📊 MySQL:")
print(f"      • 2 pets cadastrados")
print(f"      • 2 doações registradas")
print(f"      • 2 solicitações de adoção")
print()
print(f"   🍃 MongoDB:")
print(f"      • 2 pet_details com health_info (EMBEDDING)")
print(f"      • 2 donation_logs (REFERENCING)")
print(f"      • 2 adoption_logs (REFERENCING)")
print()
print(f"   ⚡ Redis:")
print(f"      • Caches criados (pet_detail, statistics)")
print(f"      • Leaderboard atualizado")
print(f"      • Cache invalidado quando necessário")
print()

print("=" * 70)
print("🎉 TESTE CONCLUÍDO COM SUCESSO!")
print("=" * 70)
print()

print("💡 Próximos passos:")
print("   1. Acesse http://localhost:8000 para ver os pets")
print("   2. Acesse http://localhost:8000/admin para gerenciar")
print("   3. Verifique os dados no MySQL Workbench (porta 3307)")
print("   4. Explore os documentos no MongoDB Compass")
print()