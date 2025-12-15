# Схема базы данных PostgreSQL

## 📊 ERD Diagram (Entity Relationship Diagram)

```
users ──┬── bots (created_by)
        ├── prompts (created_by)
        ├── documents (created_by)
        ├── collections (created_by)
        └── audit_logs (user_id)

bots ───┬── prompts (bot_id)
        ├── collections (collection_id) [many-to-one]
        ├── analytics (bot_id)
        └── ab_tests (bot_id)

collections ── documents (collection_id)

prompts ────┬── prompt_versions (prompt_id)
            ├── ab_tests (ab_test_id)
            └── analytics (prompt_id)

documents ──┬── document_usage (document_id)
            └── document_versions (document_id)

analytics ──── document_usage (analytics_id)
```

---

## 📋 Таблицы базы данных

### 1. users - Пользователи админ-панели

```sql
CREATE TABLE users (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    email VARCHAR(255) UNIQUE NOT NULL,
    username VARCHAR(100) UNIQUE NOT NULL,
    hashed_password VARCHAR(255) NOT NULL,
    full_name VARCHAR(255),
    role VARCHAR(50) NOT NULL DEFAULT 'viewer', -- admin, editor, viewer
    is_active BOOLEAN DEFAULT TRUE,
    is_superuser BOOLEAN DEFAULT FALSE,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    last_login_at TIMESTAMP
);

CREATE INDEX idx_users_email ON users(email);
CREATE INDEX idx_users_username ON users(username);
CREATE INDEX idx_users_role ON users(role);
```

**Описание полей:**
- `id` - UUID пользователя (PK)
- `email` - Email (уникальный, для входа)
- `username` - Имя пользователя (уникальное)
- `hashed_password` - Хешированный пароль (bcrypt)
- `role` - Роль: `admin`, `editor`, `viewer`
  - **admin**: полный доступ (все операции)
  - **editor**: может создавать/редактировать боты, промпты, документы
  - **viewer**: только просмотр
- `is_active` - Активен ли пользователь
- `is_superuser` - Суперпользователь (полный доступ)

---

### 2. bots - Telegram боты

```sql
CREATE TABLE bots (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    name VARCHAR(255) NOT NULL,
    telegram_token VARCHAR(255) UNIQUE NOT NULL,
    bot_username VARCHAR(100) UNIQUE NOT NULL,
    description TEXT,

    -- Конфигурация
    is_active BOOLEAN DEFAULT TRUE,
    openai_model VARCHAR(100) DEFAULT 'gpt-4o-mini',
    temperature FLOAT DEFAULT 0.7,
    top_k INTEGER DEFAULT 3,

    -- Связи
    collection_id UUID REFERENCES collections(id) ON DELETE SET NULL,
    active_prompt_id UUID REFERENCES prompts(id) ON DELETE SET NULL,

    -- Метаданные
    created_by UUID REFERENCES users(id) ON DELETE SET NULL,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

CREATE INDEX idx_bots_username ON bots(bot_username);
CREATE INDEX idx_bots_is_active ON bots(is_active);
CREATE INDEX idx_bots_collection_id ON bots(collection_id);
```

**Описание полей:**
- `telegram_token` - Токен от @BotFather
- `bot_username` - Username бота (без @)
- `is_active` - Активен ли бот
- `openai_model` - Модель LLM (gpt-4o-mini, gpt-4o, etc.)
- `temperature` - Температура генерации (0.0-2.0)
- `top_k` - Количество документов для контекста
- `collection_id` - Связь с коллекцией Qdrant
- `active_prompt_id` - Активный промпт бота

---

### 3. collections - Коллекции Qdrant

```sql
CREATE TABLE collections (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    name VARCHAR(255) UNIQUE NOT NULL,
    qdrant_collection_name VARCHAR(255) UNIQUE NOT NULL,
    description TEXT,

    -- Конфигурация
    embedding_model VARCHAR(100) DEFAULT 'text-embedding-3-small',
    vector_size INTEGER DEFAULT 1536,
    distance_metric VARCHAR(50) DEFAULT 'Cosine', -- Cosine, Euclidean, Dot

    -- Статистика
    documents_count INTEGER DEFAULT 0,
    vectors_count INTEGER DEFAULT 0,
    last_sync_at TIMESTAMP,

    -- Метаданные
    created_by UUID REFERENCES users(id) ON DELETE SET NULL,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

CREATE INDEX idx_collections_name ON collections(qdrant_collection_name);
```

**Описание полей:**
- `name` - Человекочитаемое название
- `qdrant_collection_name` - Название коллекции в Qdrant (латиница, snake_case)
- `embedding_model` - Модель для embeddings (text-embedding-3-small, text-embedding-3-large)
- `vector_size` - Размерность векторов (1536 для text-embedding-3-small)
- `distance_metric` - Метрика расстояния для поиска
- `documents_count` - Количество документов в PostgreSQL
- `vectors_count` - Количество векторов в Qdrant

---

### 4. prompts - Промпты для ботов

```sql
CREATE TABLE prompts (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    bot_id UUID NOT NULL REFERENCES bots(id) ON DELETE CASCADE,

    -- Основные поля
    name VARCHAR(255) NOT NULL,
    description TEXT,
    content TEXT NOT NULL,

    -- Версионирование
    version INTEGER DEFAULT 1,
    is_active BOOLEAN DEFAULT TRUE,
    parent_version_id UUID REFERENCES prompts(id) ON DELETE SET NULL,

    -- A/B тестирование
    ab_test_id UUID REFERENCES ab_tests(id) ON DELETE SET NULL,
    ab_test_weight FLOAT DEFAULT 1.0, -- Вес для A/B теста (0.0-1.0)

    -- Метаданные
    created_by UUID REFERENCES users(id) ON DELETE SET NULL,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

CREATE INDEX idx_prompts_bot_id ON prompts(bot_id);
CREATE INDEX idx_prompts_is_active ON prompts(is_active);
CREATE INDEX idx_prompts_ab_test_id ON prompts(ab_test_id);
CREATE UNIQUE INDEX idx_prompts_unique ON prompts(bot_id, name, version);
```

**Описание полей:**
- `content` - Системный промпт (текст)
- `version` - Версия промпта (инкрементируется при обновлении)
- `is_active` - Активна ли эта версия (только одна активная версия на бота)
- `parent_version_id` - Родительская версия (для связи версий)
- `ab_test_id` - ID A/B теста (если промпт участвует в тесте)
- `ab_test_weight` - Вес в A/B тесте (0.5 = 50% трафика)

**Логика версионирования:**
При обновлении промпта создаётся новая запись с `version = version + 1`

---

### 5. prompt_versions - История версий промптов

```sql
CREATE TABLE prompt_versions (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    prompt_id UUID NOT NULL REFERENCES prompts(id) ON DELETE CASCADE,

    -- Данные версии
    version INTEGER NOT NULL,
    content TEXT NOT NULL,
    change_description TEXT,

    -- Метаданные
    created_by UUID REFERENCES users(id) ON DELETE SET NULL,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

CREATE INDEX idx_prompt_versions_prompt_id ON prompt_versions(prompt_id);
CREATE INDEX idx_prompt_versions_created_at ON prompt_versions(created_at);
CREATE UNIQUE INDEX idx_prompt_versions_unique ON prompt_versions(prompt_id, version);
```

**Описание:**
Дублирует содержимое каждой версии промпта для истории.
При создании новой версии промпта, старая версия копируется сюда.

---

### 6. ab_tests - A/B тесты промптов

```sql
CREATE TABLE ab_tests (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    bot_id UUID NOT NULL REFERENCES bots(id) ON DELETE CASCADE,

    -- Основные поля
    name VARCHAR(255) NOT NULL,
    description TEXT,

    -- Конфигурация
    is_active BOOLEAN DEFAULT TRUE,
    start_date TIMESTAMP,
    end_date TIMESTAMP,

    -- Метрики
    total_requests INTEGER DEFAULT 0,
    variant_a_requests INTEGER DEFAULT 0,
    variant_b_requests INTEGER DEFAULT 0,
    variant_a_success_rate FLOAT DEFAULT 0.0,
    variant_b_success_rate FLOAT DEFAULT 0.0,

    -- Метаданные
    created_by UUID REFERENCES users(id) ON DELETE SET NULL,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

CREATE INDEX idx_ab_tests_bot_id ON ab_tests(bot_id);
CREATE INDEX idx_ab_tests_is_active ON ab_tests(is_active);
```

**Описание:**
Для A/B тестирования нужно создать 2 промпта с одинаковым `ab_test_id`.
Бот случайным образом выбирает промпт на основе `ab_test_weight`.

---

### 7. documents - Документы знаний

```sql
CREATE TABLE documents (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    collection_id UUID NOT NULL REFERENCES collections(id) ON DELETE CASCADE,

    -- Основные поля
    title VARCHAR(500),
    content TEXT NOT NULL,

    -- Метаданные документа
    metadata JSONB DEFAULT '{}',
    category VARCHAR(100),
    tags TEXT[], -- Массив тегов
    source VARCHAR(255),

    -- Версионирование
    version INTEGER DEFAULT 1,
    is_active BOOLEAN DEFAULT TRUE,
    parent_version_id UUID REFERENCES documents(id) ON DELETE SET NULL,

    -- Qdrant связь
    qdrant_point_id UUID, -- ID точки в Qdrant
    is_synced BOOLEAN DEFAULT FALSE,
    last_sync_at TIMESTAMP,

    -- Статистика использования
    usage_count INTEGER DEFAULT 0,
    last_used_at TIMESTAMP,

    -- Метаданные
    created_by UUID REFERENCES users(id) ON DELETE SET NULL,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

CREATE INDEX idx_documents_collection_id ON documents(collection_id);
CREATE INDEX idx_documents_category ON documents(category);
CREATE INDEX idx_documents_tags ON documents USING GIN(tags);
CREATE INDEX idx_documents_is_synced ON documents(is_synced);
CREATE INDEX idx_documents_is_active ON documents(is_active);
CREATE INDEX idx_documents_qdrant_point_id ON documents(qdrant_point_id);
CREATE INDEX idx_documents_metadata ON documents USING GIN(metadata);
CREATE INDEX idx_documents_content_fts ON documents USING GIN(to_tsvector('russian', content));
CREATE UNIQUE INDEX idx_documents_unique ON documents(collection_id, title, version);
```

**Описание полей:**
- `title` - Заголовок документа (опционально)
- `content` - Текст документа (основное содержимое)
- `metadata` - Дополнительные метаданные (JSONB)
- `category` - Категория (prices, info, rules, etc.)
- `tags` - Массив тегов для фильтрации
- `source` - Источник документа
- `version` - Версия документа (инкрементируется при обновлении)
- `is_active` - Активна ли эта версия (только одна активная версия на документ)
- `parent_version_id` - Родительская версия (для связи версий)
- `qdrant_point_id` - UUID точки в Qdrant (для связи)
- `is_synced` - Синхронизирован ли документ с Qdrant
- `usage_count` - Сколько раз документ был найден в поиске
- `last_used_at` - Когда последний раз использовался

**Индексы:**
- GIN index на tags для быстрого поиска по тегам
- GIN index на metadata для поиска в JSONB
- GIN index на content для полнотекстового поиска

**Логика версионирования:**
При обновлении документа создаётся новая запись с `version = version + 1`
Старая версия копируется в таблицу `document_versions`
В Qdrant обновляется только активная версия документа

---

### 8. document_versions - История версий документов

```sql
CREATE TABLE document_versions (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    document_id UUID NOT NULL REFERENCES documents(id) ON DELETE CASCADE,

    -- Данные версии
    version INTEGER NOT NULL,
    title VARCHAR(500),
    content TEXT NOT NULL,
    metadata JSONB DEFAULT '{}',
    category VARCHAR(100),
    tags TEXT[],
    source VARCHAR(255),
    change_description TEXT,

    -- Метаданные
    created_by UUID REFERENCES users(id) ON DELETE SET NULL,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

CREATE INDEX idx_document_versions_document_id ON document_versions(document_id);
CREATE INDEX idx_document_versions_created_at ON document_versions(created_at);
CREATE UNIQUE INDEX idx_document_versions_unique ON document_versions(document_id, version);
```

**Описание:**
Дублирует содержимое каждой версии документа для истории.
При создании новой версии документа, старая версия копируется сюда.
Позволяет отслеживать все изменения документа: кто, когда и что изменил.

**Важно:**
- Только активная версия документа синхронизируется с Qdrant
- Старые версии хранятся только в PostgreSQL для аудита
- При откате на старую версию создаётся новая активная версия с содержимым старой

---

### 9. analytics - Аналитика использования

```sql
CREATE TABLE analytics (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    bot_id UUID NOT NULL REFERENCES bots(id) ON DELETE CASCADE,

    -- Пользователь Telegram
    telegram_user_id BIGINT NOT NULL,
    telegram_username VARCHAR(100),

    -- Запрос
    query TEXT NOT NULL,
    query_embedding_preview TEXT, -- Первые N чисел вектора для отладки

    -- Результаты поиска
    found_documents_count INTEGER DEFAULT 0,
    top_document_ids UUID[], -- Массив ID найденных документов

    -- Использованный промпт
    prompt_id UUID REFERENCES prompts(id) ON DELETE SET NULL,
    prompt_version INTEGER,

    -- Ответ
    response_length INTEGER,
    response_time_ms INTEGER,

    -- Успешность
    is_successful BOOLEAN DEFAULT TRUE,
    error_message TEXT,

    -- Tool calling
    tool_called VARCHAR(100), -- create_booking, etc.
    tool_success BOOLEAN,

    -- Метаданные
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

CREATE INDEX idx_analytics_bot_id ON analytics(bot_id);
CREATE INDEX idx_analytics_telegram_user_id ON analytics(telegram_user_id);
CREATE INDEX idx_analytics_prompt_id ON analytics(prompt_id);
CREATE INDEX idx_analytics_created_at ON analytics(created_at);
CREATE INDEX idx_analytics_query_fts ON analytics USING GIN(to_tsvector('russian', query));
```

**Описание полей:**
- `telegram_user_id` - ID пользователя в Telegram
- `query` - Текст запроса пользователя
- `found_documents_count` - Сколько документов нашлось
- `top_document_ids` - ID найденных документов (массив)
- `prompt_id` - Какой промпт использовался
- `response_time_ms` - Время ответа в миллисекундах
- `is_successful` - Успешен ли ответ
- `tool_called` - Название вызванной функции (tool calling)

---

### 10. document_usage - Статистика использования документов

```sql
CREATE TABLE document_usage (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    document_id UUID NOT NULL REFERENCES documents(id) ON DELETE CASCADE,
    analytics_id UUID NOT NULL REFERENCES analytics(id) ON DELETE CASCADE,

    -- Метрики релевантности
    similarity_score FLOAT,
    rank_position INTEGER, -- Позиция в результатах поиска (1, 2, 3...)

    -- Метаданные
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

CREATE INDEX idx_document_usage_document_id ON document_usage(document_id);
CREATE INDEX idx_document_usage_analytics_id ON document_usage(analytics_id);
CREATE INDEX idx_document_usage_created_at ON document_usage(created_at);
```

**Описание:**
Связывает запросы пользователей (analytics) с найденными документами.
Позволяет понять какие документы наиболее релевантны для каких запросов.

---

### 11. audit_logs - Логи действий пользователей

```sql
CREATE TABLE audit_logs (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),

    -- Кто
    user_id UUID REFERENCES users(id) ON DELETE SET NULL,
    user_email VARCHAR(255),

    -- Что
    action VARCHAR(100) NOT NULL, -- create, update, delete, login, etc.
    entity_type VARCHAR(100) NOT NULL, -- bot, prompt, document, etc.
    entity_id UUID,

    -- Детали
    description TEXT,
    old_values JSONB,
    new_values JSONB,

    -- Метаданные запроса
    ip_address VARCHAR(45),
    user_agent TEXT,

    -- Временная метка
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

CREATE INDEX idx_audit_logs_user_id ON audit_logs(user_id);
CREATE INDEX idx_audit_logs_action ON audit_logs(action);
CREATE INDEX idx_audit_logs_entity_type ON audit_logs(entity_type);
CREATE INDEX idx_audit_logs_entity_id ON audit_logs(entity_id);
CREATE INDEX idx_audit_logs_created_at ON audit_logs(created_at);
```

**Описание полей:**
- `action` - Действие: create, update, delete, login, logout
- `entity_type` - Тип сущности: bot, prompt, document, collection, user
- `old_values` - Старые значения (JSONB) - для update/delete
- `new_values` - Новые значения (JSONB) - для create/update
- `ip_address` - IP адрес пользователя
- `user_agent` - User-Agent браузера

---

## 🔍 Примеры SQL запросов

### 1. Получить активный промпт для бота

```sql
SELECT p.*
FROM prompts p
JOIN bots b ON b.id = p.bot_id
WHERE b.id = $1
  AND p.is_active = TRUE
LIMIT 1;
```

### 2. Топ 10 самых используемых документов

```sql
SELECT d.id, d.title, d.content, d.usage_count
FROM documents d
WHERE d.collection_id = $1
ORDER BY d.usage_count DESC
LIMIT 10;
```

### 3. Статистика бота за последние 7 дней

```sql
SELECT
    DATE(a.created_at) as date,
    COUNT(*) as total_requests,
    AVG(a.response_time_ms) as avg_response_time,
    SUM(CASE WHEN a.is_successful = TRUE THEN 1 ELSE 0 END)::FLOAT / COUNT(*) as success_rate
FROM analytics a
WHERE a.bot_id = $1
  AND a.created_at >= NOW() - INTERVAL '7 days'
GROUP BY DATE(a.created_at)
ORDER BY date DESC;
```

### 4. Топ запросов пользователей

```sql
SELECT
    query,
    COUNT(*) as count
FROM analytics
WHERE bot_id = $1
GROUP BY query
ORDER BY count DESC
LIMIT 20;
```

### 5. Документы которые не синхронизированы с Qdrant

```sql
SELECT d.*
FROM documents d
WHERE d.collection_id = $1
  AND (d.is_synced = FALSE OR d.qdrant_point_id IS NULL);
```

### 6. История изменений промпта

```sql
SELECT pv.*
FROM prompt_versions pv
WHERE pv.prompt_id = $1
ORDER BY pv.version DESC;
```

### 7. История изменений документа

```sql
SELECT dv.*
FROM document_versions dv
WHERE dv.document_id = $1
ORDER BY dv.version DESC;
```

### 8. Получить активную версию документа

```sql
SELECT d.*
FROM documents d
WHERE d.id = $1
  AND d.is_active = TRUE
LIMIT 1;
```

### 9. Сравнить две версии документа

```sql
SELECT
    'v' || dv1.version as version_1,
    'v' || dv2.version as version_2,
    dv1.content as content_1,
    dv2.content as content_2,
    dv1.created_at as created_1,
    dv2.created_at as created_2,
    dv1.created_by as created_by_1,
    dv2.created_by as created_by_2
FROM document_versions dv1
JOIN document_versions dv2 ON dv1.document_id = dv2.document_id
WHERE dv1.document_id = $1
  AND dv1.version = $2
  AND dv2.version = $3;
```

### 10. Получить все активные документы коллекции

```sql
SELECT d.*
FROM documents d
WHERE d.collection_id = $1
  AND d.is_active = TRUE
ORDER BY d.created_at DESC;
```

### 11. Статистика A/B теста

```sql
SELECT
    ab.name,
    ab.total_requests,
    ab.variant_a_requests,
    ab.variant_b_requests,
    ab.variant_a_success_rate,
    ab.variant_b_success_rate
FROM ab_tests ab
WHERE ab.id = $1;
```

### 12. Логи действий пользователя

```sql
SELECT al.*
FROM audit_logs al
WHERE al.user_id = $1
ORDER BY al.created_at DESC
LIMIT 100;
```

---

## 🔧 Миграции Alembic

### Создание миграции

```bash
# Автогенерация миграции на основе моделей
alembic revision --autogenerate -m "Add all models"

# Применить миграции
alembic upgrade head

# Откат последней миграции
alembic downgrade -1

# Показать текущую версию
alembic current
```

### Пример миграции

```python
# alembic/versions/001_add_all_models.py

from alembic import op
import sqlalchemy as sa
from sqlalchemy.dialects import postgresql

def upgrade():
    # Создание таблицы users
    op.create_table(
        'users',
        sa.Column('id', postgresql.UUID(), nullable=False),
        sa.Column('email', sa.VARCHAR(255), nullable=False),
        sa.Column('username', sa.VARCHAR(100), nullable=False),
        # ... остальные поля
        sa.PrimaryKeyConstraint('id'),
        sa.UniqueConstraint('email'),
        sa.UniqueConstraint('username')
    )

    # Создание индексов
    op.create_index('idx_users_email', 'users', ['email'])
    op.create_index('idx_users_role', 'users', ['role'])

    # ... остальные таблицы

def downgrade():
    op.drop_table('users')
    # ... остальные таблицы
```

---

## 📈 Оптимизация и индексация

### Рекомендации по индексам:

1. **Часто используемые фильтры**: индексы на `bot_id`, `collection_id`, `is_active`
2. **Полнотекстовый поиск**: GIN индексы с `to_tsvector('russian', content)`
3. **Массивы и JSONB**: GIN индексы для `tags` и `metadata`
4. **Временные метки**: индексы на `created_at` для фильтрации по датам

### Партиционирование (для больших объёмов):

```sql
-- Партиционирование таблицы analytics по месяцам
CREATE TABLE analytics (
    -- ... поля
) PARTITION BY RANGE (created_at);

CREATE TABLE analytics_2024_12 PARTITION OF analytics
    FOR VALUES FROM ('2024-12-01') TO ('2025-01-01');

CREATE TABLE analytics_2025_01 PARTITION OF analytics
    FOR VALUES FROM ('2025-01-01') TO ('2025-02-01');
```

---

**Дата создания**: 2024-12-15
**Версия**: 1.0
