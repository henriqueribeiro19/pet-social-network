"""
Script para Popular Banco de Dados - Pet Social
Insere dados realistas em MySQL, MongoDB e Redis
"""

import requests
import json
import time
import random
from datetime import datetime, timedelta

BASE_URL = "http://localhost:8000"

print("=" * 80)
print("🌱 POPULANDO BANCO DE DADOS - PET SOCIAL NETWORK")
print("=" * 80)
print()

# ==================== DADOS DOS PETS ====================

pets_data = [
    # ===== CACHORROS (5) =====
    {
        "name": "Thor",
        "age": 3,
        "breed": "Golden Retriever",
        "species": "Cachorro",
        "description": "Cachorro dócil, carinhoso e muito brincalhão. Adora crianças e se dá bem com outros pets. Perfeito para famílias ativas.",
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
    },
    {
        "name": "Luna",
        "age": 2,
        "breed": "Labrador",
        "species": "Cachorro",
        "description": "Cadela calma e obediente. Treinada para comandos básicos. Ideal para apartamentos. Ama passeios ao ar livre.",
        "status": "disponível",
        "health_info": {
            "vaccinated": True,
            "neutered": True,
            "special_needs": "Dieta especial para alergias",
            "allergies": ["frango"],
            "medications": ["Antialérgico"],
            "weight": 28.0,
            "last_vet_visit": "2024-10-20"
        }
    },
    {
        "name": "Max",
        "age": 5,
        "breed": "Vira-lata",
        "species": "Cachorro",
        "description": "Resgatado das ruas, super carinhoso e grato. Protetor e leal. Ótimo cão de guarda. Já adaptado à vida doméstica.",
        "status": "disponível",
        "health_info": {
            "vaccinated": True,
            "neutered": True,
            "special_needs": "Exercícios diários",
            "allergies": [],
            "medications": [],
            "weight": 25.0,
            "last_vet_visit": "2024-11-01"
        }
    },
    {
        "name": "Mel",
        "age": 1,
        "breed": "Beagle",
        "species": "Cachorro",
        "description": "Filhote energética e curiosa. Adora brincar e aprender truques novos. Necessita de dono paciente para treinamento.",
        "status": "disponível",
        "health_info": {
            "vaccinated": True,
            "neutered": False,
            "special_needs": "Treinamento básico em andamento",
            "allergies": [],
            "medications": [],
            "weight": 12.5,
            "last_vet_visit": "2024-10-30"
        }
    },
    {
        "name": "Rex",
        "age": 7,
        "breed": "Pastor Alemão",
        "species": "Cachorro",
        "description": "Cão maduro e experiente. Ex-cão policial aposentado. Muito inteligente e obediente. Perfeito para quem busca segurança.",
        "status": "disponível",
        "health_info": {
            "vaccinated": True,
            "neutered": True,
            "special_needs": "Artrite leve - necessita medicação",
            "allergies": [],
            "medications": ["Anti-inflamatório"],
            "weight": 35.0,
            "last_vet_visit": "2024-11-05"
        }
    },
    
    # ===== GATOS (5) =====
    {
        "name": "Mia",
        "age": 2,
        "breed": "Siamês",
        "species": "Gato",
        "description": "Gata elegante e vocal. Adora conversar com seus donos. Muito ativa e curiosa. Precisa de atenção constante.",
        "status": "disponível",
        "health_info": {
            "vaccinated": True,
            "neutered": True,
            "special_needs": "Nenhuma",
            "allergies": [],
            "medications": [],
            "weight": 4.5,
            "last_vet_visit": "2024-09-15"
        }
    },
    {
        "name": "Felix",
        "age": 4,
        "breed": "Persa",
        "species": "Gato",
        "description": "Gato tranquilo e de pelagem longa. Ideal para apartamentos. Requer escovação regular. Adora cochilar ao sol.",
        "status": "disponível",
        "health_info": {
            "vaccinated": True,
            "neutered": True,
            "special_needs": "Escovação diária",
            "allergies": [],
            "medications": [],
            "weight": 5.2,
            "last_vet_visit": "2024-10-10"
        }
    },
    {
        "name": "Nina",
        "age": 1,
        "breed": "Vira-lata",
        "species": "Gato",
        "description": "Gatinha resgatada filhote. Muito carinhosa e brincalhona. Adora arranhadores e brinquedos. Adaptável a qualquer ambiente.",
        "status": "disponível",
        "health_info": {
            "vaccinated": True,
            "neutered": True,
            "special_needs": "Nenhuma",
            "allergies": [],
            "medications": [],
            "weight": 3.8,
            "last_vet_visit": "2024-11-01"
        }
    },
    {
        "name": "Simba",
        "age": 3,
        "breed": "Maine Coon",
        "species": "Gato",
        "description": "Gato de porte grande e majestoso. Muito dócil e sociável. Adora brincar com água. Perfeito para famílias com crianças.",
        "status": "disponível",
        "health_info": {
            "vaccinated": True,
            "neutered": True,
            "special_needs": "Nenhuma",
            "allergies": [],
            "medications": [],
            "weight": 7.5,
            "last_vet_visit": "2024-10-25"
        }
    },
    {
        "name": "Pandora",
        "age": 6,
        "breed": "Angorá",
        "species": "Gato",
        "description": "Gata madura e independente. Muito limpa e silenciosa. Ideal para pessoas que trabalham fora. Carinhosa nos momentos certos.",
        "status": "disponível",
        "health_info": {
            "vaccinated": True,
            "neutered": True,
            "special_needs": "Nenhuma",
            "allergies": [],
            "medications": [],
            "weight": 4.0,
            "last_vet_visit": "2024-09-20"
        }
    },
    
    # ===== COELHOS (5) =====
    {
        "name": "Tambor",
        "age": 1,
        "breed": "Mini Coelho",
        "species": "Coelho",
        "description": "Coelhinho adorável e peludo. Muito dócil e calmo. Perfeito para crianças. Adora cenouras e verduras frescas.",
        "status": "disponível",
        "health_info": {
            "vaccinated": True,
            "neutered": True,
            "special_needs": "Dieta rica em fibras",
            "allergies": [],
            "medications": [],
            "weight": 1.2,
            "last_vet_visit": "2024-10-15"
        }
    },
    {
        "name": "Floquinho",
        "age": 2,
        "breed": "Angorá",
        "species": "Coelho",
        "description": "Coelho de pelo longo e macio. Muito sociável com humanos. Requer escovação regular. Adora ser acariciado.",
        "status": "disponível",
        "health_info": {
            "vaccinated": True,
            "neutered": True,
            "special_needs": "Escovação semanal",
            "allergies": [],
            "medications": [],
            "weight": 1.5,
            "last_vet_visit": "2024-09-30"
        }
    },
    {
        "name": "Orelhão",
        "age": 3,
        "breed": "Rex",
        "species": "Coelho",
        "description": "Coelho grande e imponente. Muito calmo e tranquilo. Ideal para quem tem espaço. Adora explorar o jardim.",
        "status": "disponível",
        "health_info": {
            "vaccinated": True,
            "neutered": True,
            "special_needs": "Espaço para exercícios",
            "allergies": [],
            "medications": [],
            "weight": 2.0,
            "last_vet_visit": "2024-10-20"
        }
    },
    {
        "name": "Pompom",
        "age": 1,
        "breed": "Holandês",
        "species": "Coelho",
        "description": "Coelhinha pequena e fofa. Muito ativa e brincalhona. Adora saltar e correr. Perfeita para apartamentos.",
        "status": "disponível",
        "health_info": {
            "vaccinated": True,
            "neutered": False,
            "special_needs": "Nenhuma",
            "allergies": [],
            "medications": [],
            "weight": 0.9,
            "last_vet_visit": "2024-11-01"
        }
    },
    {
        "name": "Fofão",
        "age": 4,
        "breed": "Lion Head",
        "species": "Coelho",
        "description": "Coelho com juba de leão. Muito peculiar e charmoso. Dócil e amigável. Adora crianças e outros pets.",
        "status": "disponível",
        "health_info": {
            "vaccinated": True,
            "neutered": True,
            "special_needs": "Limpeza de pelos ao redor da cabeça",
            "allergies": [],
            "medications": [],
            "weight": 1.3,
            "last_vet_visit": "2024-10-05"
        }
    },
    
    # ===== PÁSSAROS (5) =====
    {
        "name": "Piu-Piu",
        "age": 2,
        "breed": "Canário",
        "species": "Pássaro",
        "description": "Canário cantante de voz melodiosa. Ativo e alegre. Enche a casa de música. Fácil manutenção.",
        "status": "disponível",
        "health_info": {
            "vaccinated": False,
            "neutered": False,
            "special_needs": "Gaiola espaçosa",
            "allergies": [],
            "medications": [],
            "weight": 0.025,
            "last_vet_visit": "2024-08-10"
        }
    },
    {
        "name": "Loro",
        "age": 5,
        "breed": "Papagaio",
        "species": "Pássaro",
        "description": "Papagaio inteligente que fala várias palavras. Muito sociável e divertido. Necessita de atenção e interação diária.",
        "status": "disponível",
        "health_info": {
            "vaccinated": False,
            "neutered": False,
            "special_needs": "Estimulação mental e brinquedos",
            "allergies": [],
            "medications": [],
            "weight": 0.4,
            "last_vet_visit": "2024-09-15"
        }
    },
    {
        "name": "Kiki",
        "age": 3,
        "breed": "Calopsita",
        "species": "Pássaro",
        "description": "Calopsita dócil e carinhosa. Adora ficar no ombro do dono. Pode ser treinada para assobiar músicas.",
        "status": "disponível",
        "health_info": {
            "vaccinated": False,
            "neutered": False,
            "special_needs": "Nenhuma",
            "allergies": [],
            "medications": [],
            "weight": 0.1,
            "last_vet_visit": "2024-10-01"
        }
    },
    {
        "name": "Azulão",
        "age": 1,
        "breed": "Periquito",
        "species": "Pássaro",
        "description": "Periquito azul vibrante. Muito ativo e brincalhão. Ideal para quem quer começar com aves. Fácil de cuidar.",
        "status": "disponível",
        "health_info": {
            "vaccinated": False,
            "neutered": False,
            "special_needs": "Nenhuma",
            "allergies": [],
            "medications": [],
            "weight": 0.04,
            "last_vet_visit": "2024-10-20"
        }
    },
    {
        "name": "Safira",
        "age": 4,
        "breed": "Agapornis",
        "species": "Pássaro",
        "description": "Inseparável carinhoso e companheiro. Forma laços fortes com o dono. Colorido e encantador.",
        "status": "disponível",
        "health_info": {
            "vaccinated": False,
            "neutered": False,
            "special_needs": "Companhia constante",
            "allergies": [],
            "medications": [],
            "weight": 0.05,
            "last_vet_visit": "2024-09-25"
        }
    },
    
    # ===== OUTROS (5) =====
    {
        "name": "Spike",
        "age": 3,
        "breed": "Iguana Verde",
        "species": "Outro",
        "description": "Iguana dócil e fascinante. Perfeita para quem gosta de répteis. Requer terrário específico e alimentação vegetariana.",
        "status": "disponível",
        "health_info": {
            "vaccinated": False,
            "neutered": False,
            "special_needs": "Terrário com aquecimento e UVB",
            "allergies": [],
            "medications": [],
            "weight": 1.5,
            "last_vet_visit": "2024-07-15"
        }
    },
    {
        "name": "Nemo",
        "age": 1,
        "breed": "Peixe Betta",
        "species": "Outro",
        "description": "Peixe betta de cores vibrantes. Fácil manutenção. Ideal para pequenos espaços. Muito resistente.",
        "status": "disponível",
        "health_info": {
            "vaccinated": False,
            "neutered": False,
            "special_needs": "Aquário mínimo 5 litros",
            "allergies": [],
            "medications": [],
            "weight": 0.003,
            "last_vet_visit": "2024-06-01"
        }
    },
    {
        "name": "Speedy",
        "age": 2,
        "breed": "Hamster Sírio",
        "species": "Outro",
        "description": "Hamster fofo e ativo. Adora correr na rodinha. Perfeito para crianças. Baixa manutenção.",
        "status": "disponível",
        "health_info": {
            "vaccinated": False,
            "neutered": False,
            "special_needs": "Gaiola com rodinha",
            "allergies": [],
            "medications": [],
            "weight": 0.15,
            "last_vet_visit": "2024-08-20"
        }
    },
    {
        "name": "Toby",
        "age": 5,
        "breed": "Porquinho-da-Índia",
        "species": "Outro",
        "description": "Porquinho sociável e vocal. Adora interagir e emitir sons. Perfeito para famílias. Precisa de companhia.",
        "status": "disponível",
        "health_info": {
            "vaccinated": False,
            "neutered": False,
            "special_needs": "Vitamina C diária",
            "allergies": [],
            "medications": ["Suplemento vitamínico"],
            "weight": 1.0,
            "last_vet_visit": "2024-09-10"
        }
    },
    {
        "name": "Flash",
        "age": 1,
        "breed": "Tartaruga Tigre d'água",
        "species": "Outro",
        "description": "Tartaruga aquática adorável. Muito resistente e longeva. Perfeita para quem quer um pet duradouro.",
        "status": "disponível",
        "health_info": {
            "vaccinated": False,
            "neutered": False,
            "special_needs": "Aquaterrário com área seca e água",
            "allergies": [],
            "medications": [],
            "weight": 0.2,
            "last_vet_visit": "2024-10-01"
        }
    }
]

# ==================== DADOS DOS DOADORES ====================

donors = [
    {"name": "Maria Silva", "email": "maria.silva@email.com"},
    {"name": "João Santos", "email": "joao.santos@email.com"},
    {"name": "Ana Costa", "email": "ana.costa@email.com"},
    {"name": "Carlos Oliveira", "email": "carlos.oliveira@email.com"},
    {"name": "Fernanda Lima", "email": "fernanda.lima@email.com"},
    {"name": "Pedro Alves", "email": "pedro.alves@email.com"},
    {"name": "Julia Souza", "email": "julia.souza@email.com"},
    {"name": "Ricardo Ferreira", "email": "ricardo.ferreira@email.com"},
    {"name": "Patricia Mendes", "email": "patricia.mendes@email.com"},
    {"name": "Lucas Rocha", "email": "lucas.rocha@email.com"},
    {"name": "Camila Martins", "email": "camila.martins@email.com"},
    {"name": "Bruno Cardoso", "email": "bruno.cardoso@email.com"},
    {"name": "Amanda Ribeiro", "email": "amanda.ribeiro@email.com"},
    {"name": "Felipe Araújo", "email": "felipe.araujo@email.com"},
    {"name": "Juliana Barros", "email": "juliana.barros@email.com"},
]

donation_messages = [
    "Ajudando a encontrar um lar! ❤️",
    "Que Deus abençoe este animalzinho!",
    "Espero que encontre uma família amorosa.",
    "Contribuindo para o bem-estar animal.",
    "Todos merecem amor e cuidado!",
    "Fazendo minha parte pelo mundo.",
    "Animais são vida! 🐾",
    "Ajudando quem precisa.",
    "Pequena contribuição, grande impacto!",
    "Que encontre um lar cheio de amor.",
    "Apoiando a causa animal!",
    "Juntos fazemos a diferença.",
    "Amor pelos animais sempre!",
    "Solidariedade em ação.",
    "Por um mundo melhor para os pets."
]

# ==================== FUNÇÃO PRINCIPAL ====================

def populate():
    pet_ids = []
    
    # 1. CRIAR PETS
    print("📝 ETAPA 1: Criando 25 pets (5 de cada espécie)")
    print("-" * 80)
    
    species_count = {"Cachorro": 0, "Gato": 0, "Coelho": 0, "Pássaro": 0, "Outro": 0}
    
    for i, pet in enumerate(pets_data, 1):
        try:
            response = requests.post(f"{BASE_URL}/api/pets", json=pet)
            if response.status_code == 200:
                result = response.json()
                pet_id = result['pet_id']
                pet_ids.append(pet_id)
                species_count[pet['species']] += 1
                
                print(f"   [{i:2d}/25] ✅ {pet['species']:10s} - {pet['name']:15s} (ID: {pet_id})")
            else:
                print(f"   [{i:2d}/25] ❌ Erro ao criar {pet['name']}")
            
            time.sleep(0.3)
        except Exception as e:
            print(f"   [{i:2d}/25] ❌ Erro: {e}")
    
    print()
    print("📊 Resumo de Pets Criados:")
    for species, count in species_count.items():
        print(f"   • {species}: {count} pets")
    
    print()
    print(f"✅ {len(pet_ids)} pets criados com sucesso!")
    print()
    
    time.sleep(2)
    
    # 2. CRIAR DOAÇÕES
    print("-" * 80)
    print("💰 ETAPA 2: Criando doações variadas")
    print("-" * 80)
    
    donation_count = 0
    total_donated = 0
    
    # Cada pet recebe entre 2 a 5 doações
    for pet_id in pet_ids:
        num_donations = random.randint(2, 5)
        
        for _ in range(num_donations):
            donor = random.choice(donors)
            amount = random.choice([25.00, 50.00, 75.00, 100.00, 150.00, 200.00, 250.00])
            message = random.choice(donation_messages)
            
            donation_data = {
                "pet_id": pet_id,
                "user_name": donor["name"],
                "user_email": donor["email"],
                "amount": amount,
                "message": message
            }
            
            try:
                response = requests.post(f"{BASE_URL}/api/donations", json=donation_data)
                if response.status_code == 200:
                    donation_count += 1
                    total_donated += amount
                    print(f"   [{donation_count:3d}] ✅ R$ {amount:7.2f} - {donor['name']:20s} → Pet {pet_id}")
                
                time.sleep(0.2)
            except Exception as e:
                print(f"   ❌ Erro na doação: {e}")
    
    print()
    print(f"✅ {donation_count} doações criadas!")
    print(f"💰 Total arrecadado: R$ {total_donated:.2f}")
    print()
    
    time.sleep(2)
    
    # 3. CRIAR SOLICITAÇÕES DE ADOÇÃO
    print("-" * 80)
    print("🏠 ETAPA 3: Criando solicitações de adoção")
    print("-" * 80)
    
    adoption_messages = [
        "Tenho uma casa com quintal grande e experiência com pets.",
        "Sempre quis adotar! Tenho todo o carinho para dar.",
        "Família estruturada buscando um novo membro.",
        "Trabalho home office e tenho tempo para dedicar.",
        "Já tenho outros pets e todos são muito sociáveis.",
        "Casa preparada e muita vontade de amar!",
        "Sou veterinária e adoro cuidar de animais.",
        "Aposentado com muito tempo livre para cuidar.",
        "Criança pedindo muito e estamos prontos!",
        "Queremos dar um lar cheio de amor."
    ]
    
    adoption_count = 0
    
    # 40% dos pets recebem solicitação de adoção
    pets_to_adopt = random.sample(pet_ids, k=int(len(pet_ids) * 0.4))
    
    for pet_id in pets_to_adopt:
        adopter = random.choice(donors)
        
        adoption_data = {
            "pet_id": pet_id,
            "user_name": adopter["name"],
            "user_email": adopter["email"],
            "phone": f"(11) 9{random.randint(1000,9999)}-{random.randint(1000,9999)}",
            "message": random.choice(adoption_messages)
        }
        
        try:
            response = requests.post(f"{BASE_URL}/api/adoptions", json=adoption_data)
            if response.status_code == 200:
                adoption_count += 1
                print(f"   [{adoption_count:2d}] ✅ {adopter['name']:20s} → Pet {pet_id}")
            
            time.sleep(0.3)
        except Exception as e:
            print(f"   ❌ Erro na adoção: {e}")
    
    print()
    print(f"✅ {adoption_count} solicitações de adoção criadas!")
    print()
    
    time.sleep(2)
    
    # 4. SIMULAR VISUALIZAÇÕES
    print("-" * 80)
    print("👁️  ETAPA 4: Simulando visualizações (Redis counters)")
    print("-" * 80)
    
    view_count = 0
    
    # Cada pet recebe entre 5 a 50 visualizações
    for pet_id in pet_ids:
        views = random.randint(5, 50)
        
        for _ in range(views):
            try:
                requests.get(f"{BASE_URL}/api/pets/{pet_id}")
                view_count += 1
            except:
                pass
        
        print(f"   Pet {pet_id:2d}: {views:2d} visualizações")
    
    print()
    print(f"✅ {view_count} visualizações simuladas!")
    print()
    
    # 5. ESTATÍSTICAS FINAIS
    print("=" * 80)
    print("📊 ESTATÍSTICAS FINAIS")
    print("=" * 80)
    
    try:
        response = requests.get(f"{BASE_URL}/api/statistics")
        if response.status_code == 200:
            stats = response.json()['statistics']
            
            print()
            print(f"🐾 Pets:")
            print(f"   • Total: {stats['total_pets']}")
            print(f"   • Disponíveis: {stats['available_pets']}")
            print(f"   • Em processo: {stats['pets_in_process']}")
            print(f"   • Adotados: {stats['adopted_pets']}")
            print()
            print(f"💰 Doações:")
            print(f"   • Total de doações: {stats['total_donations']}")
            print(f"   • Valor total: R$ {stats['total_amount']:.2f}")
            print(f"   • Média por doação: R$ {stats['avg_donation']:.2f}")
            print()
            print(f"🏠 Adoções:")
            print(f"   • Solicitações pendentes: {stats['pending_adoptions']}")
            print()
    except Exception as e:
        print(f"❌ Erro ao buscar estatísticas: {e}")
    
    # 6. RESUMO DOS BANCOS
    print("=" * 80)
    print("🗄️  DADOS INSERIDOS NOS BANCOS")
    print("=" * 80)
    print()
    print("📊 MySQL (Dados Estruturados):")
    print(f"   • Tabela 'pets': {len(pet_ids)} registros")
    print(f"   • Tabela 'donations': ~{donation_count} registros")
    print(f"   • Tabela 'adoptions': {adoption_count} registros")
    print()
    print("🍃 MongoDB (Documentos Complexos):")
    print(f"   • Collection 'pet_details': {len(pet_ids)} documentos (EMBEDDING)")
    print(f"   • Collection 'donation_logs': ~{donation_count} logs (REFERENCING)")
    print(f"   • Collection 'adoption_logs': {adoption_count} logs (REFERENCING)")
    print()
    print("⚡ Redis (Cache e Contadores):")
    print(f"   • Caches criados: pet_detail:*, statistics, homepage_data")
    print(f"   • Contadores: pet_views:* para {len(pet_ids)} pets")
    print(f"   • Leaderboard: top_donors com {len(set([d['email'] for d in donors]))} doadores")
    print()
    print("=" * 80)
    print("🎉 BANCO DE DADOS POPULADO COM SUCESSO!")
    print("=" * 80)
    print()
    print("💡 Próximos passos:")
    print("   1. Acesse http://localhost:8000 para ver os pets")
    print("   2. Acesse http://localhost:8000/admin para gerenciar")
    print("   3. Use MySQL Workbench para visualizar os dados (porta 3307)")
    print("   4. Use MongoDB Compass para ver os documentos")
    print("   5. Execute: docker exec -it pet_social_redis redis-cli")
    print()

if __name__ == "__main__":
    try:
        print()
        print("⚠️  ATENÇÃO: Este script irá popular o banco com dados de teste.")
        print("   Certifique-se que a aplicação está rodando (python app.py)")
        print()
        
        input("Pressione ENTER para continuar...")
        print()
        
        start_time = time.time()
        populate()
        elapsed_time = time.time() - start_time
        
        print(f"⏱️  Tempo total: {elapsed_time:.2f} segundos")
        print()
    except KeyboardInterrupt:
        print("\n\n⚠️  Operação cancelada pelo usuário.")
    except Exception as e:
        print(f"\n\n❌ Erro fatal: {e}")
        import traceback
        traceback.print_exc()