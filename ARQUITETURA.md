# 🏗️ Arquitetura Híbrida - Pet Social Network

## 📊 Visão Geral

Sistema de rede social para adoção de pets utilizando **arquitetura híbrida** com 3 bancos de dados, cada um otimizado para seu caso de uso específico.

```
┌─────────────────────────────────────────────────────────────┐
│                    FASTAPI APPLICATION                       │
│                     (Python 3.10+)                           │
└───────┬──────────────────┬──────────────────┬───────────────┘
        │                  │                  │
        ▼                  ▼                  ▼
┌───────────────┐  ┌──────────────┐  ┌──────────────┐
│  MySQL 8.0    │  │  MongoDB 7.0 │  │  Redis 7.2   │
│               │  │              │  │              │
│ Dados         │  │ Documentos   │  │ Cache +      │
│ Estruturados  │  │ Complexos    │  │ Sessões      │
└───────────────┘  └──────────────┘  └──────────────┘
```

---

## 🎯 Divisão de Responsabilidades

### 1️⃣ MySQL - Dados Estruturados (CRUD Principal)

**Por quê?**
- Transações ACID garantidas
- Integridade referencial
- Queries SQL otimizadas
- Ideal para dados relacionais

**Armazena:**
```sql
✅ pets              - Informações principais dos pets
✅ users             - Dados dos usuários
✅ donations         - Transações financeiras
✅ adoptions         - Solicitações de adoção
```

**Modelagem (Normalizada):**

```sql
-- Tabela: pets
CREATE TABLE pets (
    id INT AUTO_INCREMENT PRIMARY KEY,
    name VARCHAR(100) NOT NULL,
    age INT NOT NULL,
    breed VARCHAR(100) NOT NULL,
    species VARCHAR(50) NOT NULL,
    description TEXT NOT NULL,
    status ENUM('disponível', 'em processo', 'adotado'),
    created_at TIMESTAMP,
    updated_at TIMESTAMP,
    INDEX idx_status (status),
    INDEX idx_species (species),
    FULLTEXT idx_search (name, breed, description)
);

-- Tabela: donations
CREATE TABLE donations (
    id INT AUTO_INCREMENT PRIMARY KEY,
    pet_id INT NOT NULL,
    user_name VARCHAR(255) NOT NULL,
    user_email VARCHAR(255) NOT NULL,
    amount DECIMAL(10, 2) NOT NULL,
    message TEXT,
    created_at TIMESTAMP,
    FOREIGN KEY (pet_id) REFERENCES pets(id) ON DELETE CASCADE
);

-- Tabela: adoptions
CREATE TABLE adoptions (
    id INT AUTO_INCREMENT PRIMARY KEY,
    pet_id INT NOT NULL,
    user_name VARCHAR(255) NOT NULL,
    user_email VARCHAR(255) NOT NULL,
    phone VARCHAR(20) NOT NULL,
    message TEXT NOT NULL,
    status ENUM('pendente', 'aprovada', 'rejeitada'),
    created_at TIMESTAMP,
    FOREIGN KEY (pet_id) REFERENCES pets(id) ON DELETE CASCADE
);
```

---

### 2️⃣ MongoDB - Documentos Complexos

**Por quê?**
- Schema flexível
- Embedding para dados relacionados
- Queries de agregação poderosas
- Ideal para documentos ricos

**Estratégias de Modelagem:**

#### ✅ EMBEDDING (Dados acessados juntos)

```javascript
// Collection: pet_details
{
  _id: ObjectId("..."),
  pet_id: 123,  // Referência ao MySQL
  
  // EMBEDDING: Informações de saúde (sempre acessadas com o pet)
  health_info: {
    vaccinated: true,
    neutered: true,
    special_needs: "Nenhuma",
    allergies: ["pólen"],
    medications: [],
    weight: 15.5,
    last_vet_visit: ISODate("2024-01-15")
  },
  
  // EMBEDDING: Histórico médico (array pequeno, < 100 items)
  medical_history: [
    {
      date: ISODate("2024-01-15"),
      procedure: "Vacinação antirrábica",
      vet: "Dr. Silva",
      notes: "Sem reações adversas"
    }
  ],
  
  // EMBEDDING: Galeria de fotos (limitada a 10 fotos)
  gallery: [
    {
      url: "https://...",
      caption: "Foto principal",
      uploaded_at: ISODate("2024-01-10"),
      is_cover: true
    }
  ],
  
  // EMBEDDING: Características comportamentais
  behavior_traits: {
    energy_level: "alta",
    sociability: "muito sociável",
    training_level: "básico",
    good_with_kids: true,
    good_with_pets: true
  },
  
  created_at: ISODate("2024-01-01"),
  updated_at: ISODate("2024-01-15")
}
```

**Justificativa EMBEDDING:**
- `health_info` → Sempre consultado com dados do pet
- `medical_history` → Array pequeno, acessado junto
- `gallery` → Limitado (max 10), exibido na página do pet
- `behavior_traits` → Estático, sempre mostrado

#### ✅ REFERENCING (Logs e históricos)

```javascript
// Collection: donation_logs (separada)
{
  _id: ObjectId("..."),
  donation_id: 456,  // Referência ao MySQL
  pet_id: 123,
  user_email: "user@email.com",
  amount: 50.00,
  metadata: {
    ip_address: "192.168.1.1",
    user_agent: "Mozilla/5.0...",
    payment_method: "credit_card"
  },
  created_at: ISODate("2024-01-20")
}

// Collection: adoption_logs (separada)
{
  _id: ObjectId("..."),
  adoption_id: 789,
  pet_id: 123,
  user_email: "adopter@email.com",
  status: "pending",
  timeline: [
    {
      status: "pending",
      timestamp: ISODate("2024-01-20"),
      note: "Solicitação recebida"
    },
    {
      status: "approved",
      timestamp: ISODate("2024-01-25"),
      note: "Aprovado após entrevista"
    }
  ]
}

// Collection: user_activity (analytics)
{
  _id: ObjectId("..."),
  user_email: "user@email.com",
  activity_type: "viewed_pet",
  details: {
    pet_id: 123,
    duration_seconds: 45
  },
  timestamp: ISODate("2024-01-20T10:30:00")
}
```

**Justificativa REFERENCING:**
- `donation_logs` → Pode crescer indefinidamente
- `adoption_logs` → Histórico completo separado
- `user_activity` → Analytics independente

---

### 3️⃣ Redis - Cache e Performance

**Por quê?**
- Latência sub-milissegundo
- TTL automático
- Estruturas de dados avançadas
- Ideal para cache e sessões

**Casos de Uso:**

#### 1. Cache de Queries (Cache-Aside Pattern)

```python
# Cache de página inicial (TTL: 2 minutos)
homepage_data = {
    "pets": [...],
    "stats": {...}
}
redis.set("homepage_data", json.dumps(homepage_data), ex=120)

# Cache de detalhes do pet (TTL: 5 minutos)
pet_detail = {...}
redis.set(f"pet_detail:{pet_id}", json.dumps(pet_detail), ex=300)

# Cache de estatísticas (TTL: 1 minuto)
statistics = {...}
redis.set("statistics", json.dumps(statistics), ex=60)
```

#### 2. Sessões de Usuário

```python
# Sessão (TTL: 1 hora)
session_data = {
    "user_id": 123,
    "username": "joao",
    "email": "joao@email.com",
    "logged_in": True
}
redis.setex(f"session:{session_id}", 3600, json.dumps(session_data))
```

#### 3. Contadores em Tempo Real

```python
# Visualizações de pet (TTL: 24 horas)
redis.incr(f"pet_views:{pet_id}")
redis.expire(f"pet_views:{pet_id}", 86400)

# Top 10 pets mais visualizados hoje
trending = []
for key in redis.keys("pet_views:*"):
    pet_id = key.split(':')[1]
    views = redis.get(key)
    trending.append({"pet_id": pet_id, "views": views})
```

#### 4. Rate Limiting

```python
# Limitar 100 requisições por minuto
rate_limit_key = f"rate_limit:{user_ip}"
current = redis.get(rate_limit_key)

if current and int(current) >= 100:
    return "Rate limit exceeded"

redis.incr(rate_limit_key)
if not current:
    redis.expire(rate_limit_key, 60)
```

#### 5. Leaderboard (Sorted Sets)

```python
# Top doadores
redis.zadd("top_donors", {"joao@email.com": 500.00})
redis.zadd("top_donors", {"maria@email.com": 300.00})

# Top 10
top_donors = redis.zrevrange("top_donors", 0, 9, withscores=True)
```

---

## 🔄 Fluxo de Dados Completo

### Exemplo: Criar um Pet

```
1. REQUEST: POST /api/pets
   {
     "name": "Thor",
     "age": 3,
     "breed": "Golden",
     "health_info": {...}
   }

2. MySQL - Inserir dados principais
   INSERT INTO pets (name, age, breed, ...)
   → Retorna pet_id = 123

3. MongoDB - Inserir dados complementares
   pet_details.insert_one({
     "pet_id": 123,
     "health_info": {...},
     "gallery": [],
     "medical_history": []
   })

4. Redis - Invalidar caches
   redis.delete("homepage_data")
   redis.delete("available_pets")
   redis.delete("statistics")

5. RESPONSE: 
   {
     "success": true,
     "pet_id": 123
   }
```

### Exemplo: Buscar Detalhes de um Pet

```
1. REQUEST: GET /api/pets/123

2. Redis - Tentar cache
   cached = redis.get("pet_detail:123")
   if cached: return cached

3. MySQL - Buscar dados principais
   SELECT * FROM pets WHERE id = 123

4. MongoDB - Buscar dados complementares
   pet_details.find_one({"pet_id": 123})

5. Combinar dados
   pet_data = {
     ...mysql_data,
     "health_info": mongo_data.health_info,
     "gallery": mongo_data.gallery
   }

6. Redis - Cachear resultado
   redis.setex("pet_detail:123", 300, json.dumps(pet_data))

7. RESPONSE: pet_data
```

### Exemplo: Fazer uma Doação

```
1. REQUEST: POST /api/donations
   {
     "pet_id": 123,
     "user_email": "joao@email.com",
     "amount": 50.00
   }

2. MySQL - Transação ACID
   INSERT INTO donations (pet_id, user_email, amount, ...)
   → Retorna donation_id = 456

3. MongoDB - Log detalhado
   donation_logs.insert_one({
     "donation_id": 456,
     "pet_id": 123,
     "metadata": {...}
   })

4. Redis - Atualizar leaderboard
   redis.zadd("top_donors", {"joao@email.com": 50.00})

5. Redis - Invalidar caches
   redis.delete(f"pet_donations:{123}")
   redis.delete(f"pet_detail:{123}")
   redis.delete("statistics")

6. RESPONSE: 
   {
     "success": true,
     "donation_id": 456
   }
```

---

## 🎯 Boas Práticas Implementadas

### MySQL
✅ Índices em campos frequentemente consultados  
✅ FULLTEXT index para busca de texto  
✅ Foreign keys para integridade referencial  
✅ ENUM para campos com valores fixos  
✅ Timestamps automáticos (created_at, updated_at)  
✅ InnoDB para transações ACID  

### MongoDB
✅ **Embedding** para dados sempre acessados juntos  
✅ **Referencing** para dados que crescem indefinidamente  
✅ Índices em pet_id, user_email, etc  
✅ Validação de schema quando necessário  
✅ Agregações para analytics complexas  
✅ TTL indexes para dados temporários  

### Redis
✅ TTLs apropriados por tipo de dado  
✅ Cache-Aside pattern (lazy loading)  
✅ Invalidação inteligente de cache  
✅ Estruturas avançadas (sorted sets, lists)  
✅ Rate limiting para proteção  
✅ Contadores atômicos  

---

## 📈 Performance Esperada

| Operação | Banco | Latência |
|----------|-------|----------|
| Buscar pet (cache hit) | Redis | < 1ms |
| Buscar pet (cache miss) | MySQL + MongoDB | < 20ms |
| Criar pet | MySQL + MongoDB | < 30ms |
| Registrar doação | MySQL + MongoDB | < 25ms |
| Estatísticas (cache) | Redis | < 1ms |
| Top trending pets | Redis | < 5ms |
| Busca full-text | MySQL | < 50ms |
| Agregação complexa | MongoDB | < 100ms |

---

## 🚀 Escalabilidade

### Horizontal Scaling

**MySQL:**
- Read replicas para leitura
- Sharding por região geográfica
- Connection pooling

**MongoDB:**
- Replica sets automáticos
- Sharding por pet_id
- Índices otimizados

**Redis:**
- Redis Cluster para particionamento
- Redis Sentinel para HA
- Read replicas

---

## 💡 Por que essa arquitetura?

### ✅ Vantagens

1. **Performance** - Cache Redis reduz 80% das queries ao MySQL/MongoDB
2. **Flexibilidade** - MongoDB permite adicionar campos sem migrations
3. **Consistência** - MySQL garante ACID para transações críticas
4. **Escalabilidade** - Cada banco escala independentemente
5. **Manutenibilidade** - Separação clara de responsabilidades
6. **Analytics** - MongoDB ideal para agregações complexas

### ⚠️ Trade-offs

1. **Complexidade** - 3 bancos para gerenciar
2. **Consistência** - Eventual consistency entre bancos
3. **Custos** - Mais infraestrutura
4. **Aprendizado** - Conhecer 3 tecnologias

---

## 🎓 Quando usar cada abordagem?

### Use EMBEDDING quando:
- Dados sempre acessados juntos (1:1 ou 1:few)
- Array pequeno (< 100 itens)
- Dados raramente alterados
- Exemplo: health_info, behavior_traits

### Use REFERENCING quando:
- Relacionamento 1:many ou many:many
- Array pode crescer muito
- Dados acessados independentemente
- Exemplo: donation_logs, user_activity

### Use CACHE quando:
- Dados lidos frequentemente
- Podem estar desatualizados por alguns segundos
- Performance crítica
- Exemplo: homepage, statistics

---

## 🔧 Ferramentas Recomendadas

**MySQL:**
- MySQL Workbench (GUI)
- DBeaver (universal)
- Adminer (web)

**MongoDB:**
- MongoDB Compass (GUI)
- Robo 3T / Studio 3T
- mongo shell

**Redis:**
- RedisInsight (GUI oficial)
- Redis Commander (web)
- redis-cli

---

## 📚 Referências

- [MySQL Performance Tips](https://dev.mysql.com/doc/refman/8.0/en/optimization.html)
- [MongoDB Data Modeling](https://www.mongodb.com/docs/manual/core/data-modeling-introduction/)
- [Redis Best Practices](https://redis.io/docs/manual/patterns/)
- [Database per Service Pattern](https://microservices.io/patterns/data/database-per-service.html)

---

**🎯 Arquitetura otimizada para performance, escalabilidade e manutenibilidade!**