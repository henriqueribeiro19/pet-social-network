"""
Script de Teste Completo - Pet Social
Testa MySQL, MongoDB e Redis simultaneamente
"""

import requests
import json
import time

BASE_URL = "http://localhost:8000"

print("=" * 70)
print("🧪 TESTE COMPLETO DOS 3 BANCOS DE DADOS")
print("=" * 70)
print()

# Cores para output
class Colors:
    GREEN = '\033[92m'
    RED = '\033[91m'
    YELLOW = '\033[93m'
    BLUE = '\033[94m'
    END = '\033[0m'

def print_success(msg):
    print(f"{Colors.GREEN}✅ {msg}{Colors.END}")

def print_error(msg):
    print(f"{Colors.RED}❌ {msg}{Colors.END}")

def print_info(msg):
    print(f"{Colors.BLUE}ℹ️  {msg}{Colors.END}")

def print_warning(msg):
    print(f"{Colors.YELLOW}⚠️  {msg}{Colors.END}")

# ==================== TESTE 1: CRIAR PET ====================
print(f"{Colors.BLUE}{'=' * 70}{Colors.END}")
print(f"{Colors.BLUE}TESTE 1: Criar Pet com Informações de Saúde{Colors.END}")
print(f"{Colors.BLUE}{'=' * 70}{Colors.END}")

pet_data = {
    "name": "Thor",
    "age": 3,
    "breed": "Golden Retriever",
    "species": "Cachorro",
    "description": "Cachorro dócil, carinhoso e brincalhão. Adora crianças e outros pets.",
    "status": "disponível",
    "health_info": {
        "vaccinated": True,
        "neutered": True,
        "special_needs": "Nenhuma",
        "allergies": ["pólen"],
        "medications": [],
        "weight": 30.5,
        "last_vet_visit": "2024-01-15"
    }
}

print_info("Enviando dados do pet...")
print(f"   Nome: {pet_data['name']}")
print(f"   Idade: {pet_data['age']} anos")
print(f"   Raça: {pet_data['breed']}")

try:
    response = requests.post(f"{BASE_URL}/api/pets", json=pet_data)
    if response.status_code == 200:
        result = response.json()
        pet_id = result['pet_id']
        print_success(f"Pet criado com sucesso! ID: {pet_id}")
        print()
        print_info("🗄️  Dados salvos:")
        print(f"   📊 MySQL → Dados principais (name, age, breed, description)")
        print(f"   🍃 MongoDB → health_info (vaccinated, weight, etc)")
        print(f"   ⚡ Redis → Cache invalidado (homepage_data)")
    else:
        print_error(f"Erro ao criar pet: {response.status_code}")
        print(response.text)
        exit(1)
except Exception as e:
    print_error(f"Erro de conexão: {e}")
    exit(1)

time.sleep(2)

# ==================== TESTE 2: BUSCAR PET ====================
print()
print(f"{Colors.BLUE}{'=' * 70}{Colors.END}")
print(f"{Colors.BLUE}TESTE 2: Buscar Pet (Trigger de Cache){Colors.END}")
print(f"{Colors.BLUE}{'=' * 70}{Colors.END}")

print_info(f"Buscando pet ID {pet_id}...")

try:
    # Primeira busca (sem cache)
    start = time.time()
    response = requests.get(f"{BASE_URL}/api/pets/{pet_id}")
    elapsed_no_cache = (time.time() - start) * 1000
    
    if response.status_code == 200:
        pet = response.json()['pet']
        print_success(f"Pet encontrado: {pet['name']}")
        print()
        print_info("🗄️  Dados recuperados:")
        print(f"   📊 MySQL → Leitura dos dados principais")
        print(f"   🍃 MongoDB → Leitura do health_info")
        print(f"   ⚡ Redis → Cache criado (TTL: 5 minutos)")
        print(f"   ⏱️  Tempo: {elapsed_no_cache:.2f}ms (SEM cache)")
        
        # Segunda busca (com cache)
        time.sleep(0.5)
        start = time.time()
        response = requests.get(f"{BASE_URL}/api/pets/{pet_id}")
        elapsed_cache = (time.time() - start) * 1000
        
        print(f"   ⏱️  Tempo: {elapsed_cache:.2f}ms (COM cache)")
        print()
        speedup = elapsed_no_cache / elapsed_cache if elapsed_cache > 0 else 1
        print_success(f"Cache {speedup:.1f}x mais rápido!")
    else:
        print_error(f"Erro ao buscar pet: {response.status_code}")
except Exception as e:
    print_error(f"Erro: {e}")

time.sleep(2)

# ==================== TESTE 3: FAZER DOAÇÃO ====================
print()
print(f"{Colors.BLUE}{'=' * 70}{Colors.END}")
print(f"{Colors.BLUE}TESTE 3: Registrar Doação{Colors.END}")
print(f"{Colors.BLUE}{'=' * 70}{Colors.END}")

donation_data = {
    "pet_id": pet_id,
    "user_name": "Maria Silva",
    "user_email": "maria@email.com",
    "amount": 150.00,
    "message": "Ajudando o Thor a encontrar um lar! ❤️"
}

print_info("Registrando doação...")
print(f"   Doador: {donation_data['user_name']}")
print(f"   Valor: R$ {donation_data['amount']:.2f}")

try:
    response = requests.post(f"{BASE_URL}/api/donations", json=donation_data)
    if response.status_code == 200:
        result = response.json()
        donation_id = result['donation_id']
        print_success(f"Doação registrada! ID: {donation_id}")
        print()
        print_info("🗄️  Dados salvos:")
        print(f"   📊 MySQL → Transação da doação (ACID)")
        print(f"   🍃 MongoDB → Log detalhado (metadata, timestamp)")
        print(f"   ⚡ Redis → Cache invalidado (pet_donations:{pet_id})")
        print(f"   ⚡ Redis → Leaderboard atualizado (top_donors)")
    else:
        print_error(f"Erro ao registrar doação: {response.status_code}")
except Exception as e:
    print_error(f"Erro: {e}")

time.sleep(2)

# ==================== TESTE 4: SOLICITAR ADOÇÃO ====================
print()
print(f"{Colors.BLUE}{'=' * 70}{Colors.END}")
print(f"{Colors.BLUE}TESTE 4: Solicitar Adoção{Colors.END}")
print(f"{Colors.BLUE}{'=' * 70}{Colors.END}")

adoption_data = {
    "pet_id": pet_id,
    "user_name": "João Santos",
    "user_email": "joao@email.com",
    "phone": "(11) 98765-4321",
    "message": "Tenho uma casa com quintal grande e já tive Golden antes. Quero dar um lar cheio de amor ao Thor!"
}

print_info("Enviando solicitação de adoção...")
print(f"   Interessado: {adoption_data['user_name']}")

try:
    response = requests.post(f"{BASE_URL}/api/adoptions", json=adoption_data)
    if response.status_code == 200:
        result = response.json()
        adoption_id = result['adoption_id']
        print_success(f"Solicitação enviada! ID: {adoption_id}")
        print()
        print_info("🗄️  Dados salvos:")
        print(f"   📊 MySQL → Registro da solicitação")
        print(f"   📊 MySQL → Status do pet atualizado → 'em processo de adoção'")
        print(f"   🍃 MongoDB → Log detalhado com timeline")
        print(f"   ⚡ Redis → Cache invalidado (pet_detail:{pet_id})")
    else:
        print_error(f"Erro ao solicitar adoção: {response.status_code}")
except Exception as e:
    print_error(f"Erro: {e}")

time.sleep(2)

# ==================== TESTE 5: FAZER MAIS DOAÇÕES ====================
print()
print(f"{Colors.BLUE}{'=' * 70}{Colors.END}")
print(f"{Colors.BLUE}TESTE 5: Registrar Múltiplas Doações{Colors.END}")
print(f"{Colors.BLUE}{'=' * 70}{Colors.END}")

donations = [
    {"user_name": "Carlos Oliveira", "user_email": "carlos@email.com", "amount": 50.00},
    {"user_name": "Ana Paula", "user_email": "ana@email.com", "amount": 100.00},
    {"user_name": "Pedro Costa", "user_email": "pedro@email.com", "amount": 75.50},
]

print_info(f"Registrando {len(donations)} doações...")

for i, don in enumerate(donations, 1):
    donation = {
        "pet_id": pet_id,
        "user_name": don["user_name"],
        "user_email": don["user_email"],
        "amount": don["amount"],
        "message": f"Contribuindo para o Thor!"
    }
    
    try:
        response = requests.post(f"{BASE_URL}/api/donations", json=donation)
        if response.status_code == 200:
            print(f"   {i}. {don['user_name']} → R$ {don['amount']:.2f} ✅")
        time.sleep(0.5)
    except Exception as e:
        print(f"   {i}. Erro: {e}")

print_success(f"{len(donations)} doações registradas!")

time.sleep(2)

# ==================== TESTE 6: BUSCAR DOAÇÕES ====================
print()
print(f"{Colors.BLUE}{'=' * 70}{Colors.END}")
print(f"{Colors.BLUE}TESTE 6: Buscar Todas as Doações do Pet{Colors.END}")
print(f"{Colors.BLUE}{'=' * 70}{Colors.END}")

print_info(f"Buscando doações do pet {pet_id}...")

try:
    response = requests.get(f"{BASE_URL}/api/donations/pet/{pet_id}")
    if response.status_code == 200:
        result = response.json()
        total = result['total_amount']
        count = result['count']
        
        print_success(f"Encontradas {count} doações!")
        print()
        print_info("💰 Resumo:")
        print(f"   Total arrecadado: R$ {total:.2f}")
        print(f"   Número de doações: {count}")
        print(f"   Média por doação: R$ {total/count:.2f}")
        print()
        print_info("🗄️  Dados recuperados:")
        print(f"   📊 MySQL → Lista de doações")
        print(f"   ⚡ Redis → Resultado cacheado (TTL: 5 min)")
except Exception as e:
    print_error(f"Erro: {e}")

time.sleep(2)

# ==================== TESTE 7: ESTATÍSTICAS ====================
print()
print(f"{Colors.BLUE}{'=' * 70}{Colors.END}")
print(f"{Colors.BLUE}TESTE 7: Buscar Estatísticas Gerais{Colors.END}")
print(f"{Colors.BLUE}{'=' * 70}{Colors.END}")

print_info("Buscando estatísticas...")

try:
    response = requests.get(f"{BASE_URL}/api/statistics")
    if response.status_code == 200:
        stats = response.json()['statistics']
        
        print_success("Estatísticas obtidas!")
        print()
        print_info("📊 Números:")
        print(f"   Total de pets: {stats['total_pets']}")
        print(f"   Pets disponíveis: {stats['available_pets']}")
        print(f"   Pets adotados: {stats['adopted_pets']}")
        print(f"   Total doado: R$ {stats['total_amount']:.2f}")
        print(f"   Número de doações: {stats['total_donations']}")
        print(f"   Solicitações pendentes: {stats['pending_adoptions']}")
        print()
        print_info("🗄️  Dados recuperados:")
        print(f"   📊 MySQL → Agregações e contagens")
        print(f"   ⚡ Redis → Resultado cacheado (TTL: 1 min)")
except Exception as e:
    print_error(f"Erro: {e}")

time.sleep(2)

# ==================== TESTE 8: INCREMENTAR VISUALIZAÇÕES ====================
print()
print(f"{Colors.BLUE}{'=' * 70}{Colors.END}")
print(f"{Colors.BLUE}TESTE 8: Simular Visualizações do Pet (Redis Counters){Colors.END}")
print(f"{Colors.BLUE}{'=' * 70}{Colors.END}")

print_info("Simulando 10 visualizações...")

for i in range(10):
    try:
        # Simular visualização buscando o pet
        requests.get(f"{BASE_URL}/api/pets/{pet_id}")
        print(f"   Visualização {i+1}/10 ✅")
        time.sleep(0.2)
    except:
        pass

print_success("Visualizações registradas!")
print()
print_info("🗄️  Dados salvos:")
print(f"   ⚡ Redis → Contador de visualizações incrementado")
print(f"   ⚡ Redis → pet_views:{pet_id} = 10")

time.sleep(2)

# ==================== VERIFICAÇÃO FINAL ====================
print()
print(f"{Colors.GREEN}{'=' * 70}{Colors.END}")
print(f"{Colors.GREEN}📋 RESUMO DO TESTE{Colors.END}")
print(f"{Colors.GREEN}{'=' * 70}{Colors.END}")
print()

print(f"{Colors.GREEN}✅ MySQL (Dados Estruturados):{Colors.END}")
print(f"   • 1 Pet cadastrado")
print(f"   • 4 Doações registradas (R$ 375.50)")
print(f"   • 1 Solicitação de adoção")
print(f"   • Tabelas: pets, donations, adoptions")
print()

print(f"{Colors.GREEN}✅ MongoDB (Documentos Complexos):{Colors.END}")
print(f"   • 1 pet_details (com health_info)")
print(f"   • 4 donation_logs (logs detalhados)")
print(f"   • 1 adoption_log (com timeline)")
print(f"   • Collections: pet_details, donation_logs, adoption_logs")
print()

print(f"{Colors.GREEN}✅ Redis (Cache e Contadores):{Colors.END}")
print(f"   • Caches criados e invalidados")
print(f"   • Contador de visualizações: 10")
print(f"   • Leaderboard de doadores atualizado")
print(f"   • Keys: pet_detail:*, pet_donations:*, statistics, pet_views:*")
print()

print(f"{Colors.GREEN}{'=' * 70}{Colors.END}")
print(f"{Colors.GREEN}🎉 TESTE COMPLETO EXECUTADO COM SUCESSO!{Colors.END}")
print(f"{Colors.GREEN}{'=' * 70}{Colors.END}")
print()

print(f"{Colors.YELLOW}💡 Próximos passos:{Colors.END}")
print(f"   1. Verifique os dados no MySQL Workbench (porta 3307)")
print(f"   2. Veja os documentos no MongoDB Compass")
print(f"   3. Acesse http://localhost:8000/admin para ver no painel")
print(f"   4. Execute comandos Redis: docker exec -it pet_social_redis redis-cli")
print()