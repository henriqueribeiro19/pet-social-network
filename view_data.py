"""
Script para Visualizar Dados dos 3 Bancos
MySQL, MongoDB e Redis
"""

import subprocess
import json

print("=" * 80)
print("🔍 VISUALIZANDO DADOS DOS BANCOS - PET SOCIAL")
print("=" * 80)
print()

# ==================== MYSQL ====================
print("📊 MYSQL - Dados Estruturados")
print("-" * 80)

mysql_queries = {
    "Total de Pets": "SELECT COUNT(*) as total FROM pets;",
    "Pets por Espécie": """
        SELECT species, COUNT(*) as quantidade 
        FROM pets 
        GROUP BY species 
        ORDER BY quantidade DESC;
    """,
    "Pets por Status": """
        SELECT status, COUNT(*) as quantidade 
        FROM pets 
        GROUP BY status;
    """,
    "Top 5 Pets (mais recentes)": """
        SELECT id, name, species, breed, age, status 
        FROM pets 
        ORDER BY created_at DESC 
        LIMIT 5;
    """,
    "Total de Doações": "SELECT COUNT(*) as total, SUM(amount) as valor_total FROM donations;",
    "Top 5 Maiores Doações": """
        SELECT d.id, d.user_name, d.amount, p.name as pet_name
        FROM donations d
        JOIN pets p ON d.pet_id = p.id
        ORDER BY d.amount DESC
        LIMIT 5;
    """,
    "Total por Pet": """
        SELECT p.name, COUNT(d.id) as num_doacoes, SUM(d.amount) as total
        FROM pets p
        LEFT JOIN donations d ON p.id = d.pet_id
        GROUP BY p.id
        HAVING num_doacoes > 0
        ORDER BY total DESC
        LIMIT 5;
    """,
    "Solicitações de Adoção": """
        SELECT COUNT(*) as total, status 
        FROM adoptions 
        GROUP BY status;
    """
}

print()
print("Executando queries no MySQL...")
print()

for title, query in mysql_queries.items():
    print(f"📌 {title}:")
    print()
    
    try:
        # Formatar query para uma linha
        query_oneline = " ".join(query.split())
        
        result = subprocess.run(
            ["docker", "exec", "pet_social_mysql", 
             "mysql", "-uroot", "-proot123", "-D", "pet_social", "-e", query_oneline],
            capture_output=True,
            text=True,
            timeout=10
        )
        
        if result.returncode == 0:
            output = result.stdout
            # Remover warnings
            lines = [line for line in output.split('\n') if not line.startswith('mysql:')]
            clean_output = '\n'.join(lines)
            print(clean_output)
        else:
            print(f"   ❌ Erro: {result.stderr}")
    except Exception as e:
        print(f"   ❌ Erro: {e}")
    
    print()

# ==================== MONGODB ====================
print()
print("=" * 80)
print("🍃 MONGODB - Documentos Complexos")
print("-" * 80)
print()

mongo_commands = {
    "Total de pet_details": 'db.pet_details.countDocuments({})',
    "Exemplo de pet_details (1)": 'db.pet_details.findOne()',
    "Total de donation_logs": 'db.donation_logs.countDocuments({})',
    "Exemplo de donation_log (1)": 'db.donation_logs.findOne()',
    "Total de adoption_logs": 'db.adoption_logs.countDocuments({})',
    "Pets com health_info completo": """
        db.pet_details.countDocuments({
            "health_info.vaccinated": {$exists: true}
        })
    """
}

print("Executando queries no MongoDB...")
print()

for title, command in mongo_commands.items():
    print(f"📌 {title}:")
    print()
    
    try:
        full_command = f"use pet_social; {command}"
        
        result = subprocess.run(
            ["docker", "exec", "pet_social_mongodb", 
             "mongosh", "--quiet", "--eval", full_command],
            capture_output=True,
            text=True,
            timeout=10
        )
        
        if result.returncode == 0:
            output = result.stdout.strip()
            # Tentar formatar JSON
            try:
                data = json.loads(output)
                print(json.dumps(data, indent=2, ensure_ascii=False))
            except:
                print(output)
        else:
            print(f"   ❌ Erro: {result.stderr}")
    except Exception as e:
        print(f"   ❌ Erro: {e}")
    
    print()

# ==================== REDIS ====================
print()
print("=" * 80)
print("⚡ REDIS - Cache e Contadores")
print("-" * 80)
print()

redis_commands = {
    "Total de Keys": "DBSIZE",
    "Todas as Keys": "KEYS *",
    "Cache de Estatísticas": "GET statistics",
    "Exemplo de Cache de Pet": "GET pet_detail:1",
    "Visualizações do Pet 1": "GET pet_views:1",
    "Top 5 Doadores (Leaderboard)": "ZREVRANGE top_donors 0 4 WITHSCORES"
}

print("Executando comandos no Redis...")
print()

for title, command in redis_commands.items():
    print(f"📌 {title}:")
    print()
    
    try:
        result = subprocess.run(
            ["docker", "exec", "pet_social_redis", 
             "redis-cli", "--no-raw"] + command.split(),
            capture_output=True,
            text=True,
            timeout=10
        )
        
        if result.returncode == 0:
            output = result.stdout.strip()
            
            # Formatar saída
            if title == "Todas as Keys":
                keys = output.split('\n')
                print(f"   Total: {len(keys)} keys")
                print()
                if len(keys) > 20:
                    print("   Primeiras 20 keys:")
                    for key in keys[:20]:
                        print(f"   • {key}")
                    print(f"   ... e mais {len(keys)-20} keys")
                else:
                    for key in keys:
                        print(f"   • {key}")
            elif "JSON" in output or output.startswith('{'):
                try:
                    data = json.loads(output)
                    print(json.dumps(data, indent=2, ensure_ascii=False))
                except:
                    print(output)
            else:
                lines = output.split('\n')
                for line in lines:
                    print(f"   {line}")
        else:
            print(f"   ❌ Erro: {result.stderr}")
    except Exception as e:
        print(f"   ❌ Erro: {e}")
    
    print()

# ==================== RESUMO ====================
print()
print("=" * 80)
print("📋 RESUMO GERAL")
print("=" * 80)
print()

print("✅ Dados verificados nos 3 bancos!")
print()
print("💡 Comandos úteis para explorar mais:")
print()
print("   MySQL:")
print("   docker exec -it pet_social_mysql mysql -uroot -proot123 pet_social")
print()
print("   MongoDB:")
print("   docker exec -it pet_social_mongodb mongosh")
print("   > use pet_social")
print("   > db.pet_details.find().pretty()")
print()
print("   Redis:")
print("   docker exec -it pet_social_redis redis-cli")
print("   > KEYS *")
print("   > GET statistics")
print()
print("   Ou acesse:")
print("   • MySQL Workbench (localhost:3307)")
print("   • MongoDB Compass (localhost:27017)")
print("   • RedisInsight (localhost:6379)")
print()
print("=" * 80)