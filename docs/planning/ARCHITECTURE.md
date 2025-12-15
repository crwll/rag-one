# Архитектура проекта

## 📁 Структура проекта

```
rag-one/
│
├── backend/                          # FastAPI Backend
│   ├── alembic/                      # Миграции БД
│   │   ├── versions/                 # Версии миграций
│   │   ├── env.py
│   │   └── alembic.ini
│   │
│   ├── app/
│   │   ├── __init__.py
│   │   ├── main.py                   # ✱ Точка входа FastAPI
│   │   │
│   │   ├── core/                     # Ядро приложения
│   │   │   ├── __init__.py
│   │   │   ├── config.py             # Pydantic Settings
│   │   │   ├── security.py           # JWT, хеширование паролей
│   │   │   ├── dependencies.py       # FastAPI dependencies
│   │   │   └── exceptions.py         # Кастомные исключения
│   │   │
│   │   ├── db/                       # База данных
│   │   │   ├── __init__.py
│   │   │   ├── session.py            # Сессии SQLAlchemy
│   │   │   ├── base.py               # Base класс для моделей
│   │   │   └── init_db.py            # Инициализация БД
│   │   │
│   │   ├── models/                   # SQLAlchemy модели (1 файл = 1 модель)
│   │   │   ├── __init__.py
│   │   │   ├── user.py               # Модель User
│   │   │   ├── bot.py                # Модель Bot
│   │   │   ├── prompt.py             # Модель Prompt
│   │   │   ├── prompt_version.py     # Модель PromptVersion
│   │   │   ├── document.py           # ✱ Модель Document (с версионированием)
│   │   │   ├── document_version.py   # ✱ Модель DocumentVersion
│   │   │   ├── collection.py         # Модель Collection
│   │   │   ├── audit_log.py          # Модель AuditLog
│   │   │   ├── analytics.py          # Модель Analytics
│   │   │   └── ab_test.py            # Модель ABTest
│   │   │
│   │   ├── schemas/                  # Pydantic схемы (1 файл = 1 сущность)
│   │   │   ├── __init__.py
│   │   │   ├── user.py               # UserCreate, UserUpdate, UserResponse
│   │   │   ├── bot.py                # BotCreate, BotUpdate, BotResponse
│   │   │   ├── prompt.py             # PromptCreate, PromptUpdate, PromptResponse
│   │   │   ├── prompt_version.py     # PromptVersionCreate, PromptVersionResponse
│   │   │   ├── document.py           # DocumentCreate, DocumentUpdate, DocumentResponse
│   │   │   ├── document_version.py   # DocumentVersionCreate, DocumentVersionResponse
│   │   │   ├── collection.py         # CollectionCreate, CollectionResponse
│   │   │   ├── audit_log.py          # AuditLogResponse
│   │   │   ├── analytics.py          # AnalyticsResponse, StatsResponse
│   │   │   ├── ab_test.py            # ABTestCreate, ABTestResponse
│   │   │   ├── auth.py               # Token, Login, Register
│   │   │   └── common.py             # Общие схемы (Pagination, Response)
│   │   │
│   │   ├── repositories/             # Паттерн Repository (1 файл = 1 репозиторий)
│   │   │   ├── __init__.py
│   │   │   ├── base.py               # Базовый репозиторий с CRUD
│   │   │   ├── user_repository.py
│   │   │   ├── bot_repository.py
│   │   │   ├── prompt_repository.py
│   │   │   ├── document_repository.py
│   │   │   ├── collection_repository.py
│   │   │   ├── audit_repository.py
│   │   │   └── analytics_repository.py
│   │   │
│   │   ├── services/                 # Бизнес-логика (1 файл = 1 сервис)
│   │   │   ├── __init__.py
│   │   │   ├── auth_service.py       # Аутентификация, JWT
│   │   │   ├── bot_service.py        # Управление ботами
│   │   │   ├── prompt_service.py     # ✱ Управление промптами
│   │   │   ├── document_service.py   # Управление документами
│   │   │   ├── qdrant_service.py     # ✱ Интеграция с Qdrant
│   │   │   ├── sync_service.py       # ✱ Синхронизация PostgreSQL ↔ Qdrant
│   │   │   ├── analytics_service.py  # Аналитика и метрики
│   │   │   ├── audit_service.py      # Логирование действий
│   │   │   └── ab_test_service.py    # A/B тестирование промптов
│   │   │
│   │   ├── api/                      # API роутеры
│   │   │   ├── __init__.py
│   │   │   ├── deps.py               # Зависимости для роутеров
│   │   │   └── v1/                   # API версия 1
│   │   │       ├── __init__.py
│   │   │       ├── auth.py           # /api/v1/auth
│   │   │       ├── users.py          # /api/v1/users
│   │   │       ├── bots.py           # /api/v1/bots
│   │   │       ├── prompts.py        # /api/v1/prompts
│   │   │       ├── documents.py      # ✱ /api/v1/documents
│   │   │       ├── collections.py    # /api/v1/collections
│   │   │       ├── analytics.py      # /api/v1/analytics
│   │   │       └── audit.py          # /api/v1/audit
│   │   │
│   │   ├── utils/                    # Утилиты
│   │   │   ├── __init__.py
│   │   │   ├── embeddings.py         # Создание embeddings
│   │   │   ├── validators.py         # Валидаторы
│   │   │   ├── formatters.py         # Форматтеры данных
│   │   │   └── csv_handler.py        # Импорт/экспорт CSV
│   │   │
│   │   └── middleware/               # Middleware
│   │       ├── __init__.py
│   │       ├── cors.py               # CORS настройки
│   │       ├── error_handler.py      # Обработка ошибок
│   │       └── audit.py              # Логирование запросов
│   │
│   ├── tests/                        # Тесты
│   │   ├── __init__.py
│   │   ├── conftest.py
│   │   ├── test_auth.py
│   │   ├── test_bots.py
│   │   ├── test_prompts.py
│   │   └── test_documents.py
│   │
│   ├── requirements.txt
│   ├── .env.example
│   └── README.md
│
├── frontend/                         # React Frontend
│   ├── public/
│   │   └── index.html
│   │
│   ├── src/
│   │   ├── main.tsx                  # Точка входа
│   │   ├── App.tsx                   # Главный компонент
│   │   │
│   │   ├── components/               # Переиспользуемые компоненты
│   │   │   ├── ui/                   # Shadcn/ui компоненты
│   │   │   │   ├── button.tsx
│   │   │   │   ├── input.tsx
│   │   │   │   ├── dialog.tsx
│   │   │   │   ├── table.tsx
│   │   │   │   ├── card.tsx
│   │   │   │   ├── dropdown-menu.tsx
│   │   │   │   ├── toast.tsx
│   │   │   │   ├── badge.tsx
│   │   │   │   ├── tabs.tsx
│   │   │   │   ├── select.tsx
│   │   │   │   ├── checkbox.tsx
│   │   │   │   ├── textarea.tsx
│   │   │   │   └── chart.tsx
│   │   │   │
│   │   │   ├── layout/               # Компоненты лейаута
│   │   │   │   ├── Sidebar.tsx
│   │   │   │   ├── Header.tsx
│   │   │   │   ├── Footer.tsx
│   │   │   │   └── MainLayout.tsx
│   │   │   │
│   │   │   ├── common/               # Общие компоненты
│   │   │   │   ├── Loader.tsx
│   │   │   │   ├── ErrorBoundary.tsx
│   │   │   │   ├── Pagination.tsx
│   │   │   │   ├── SearchBar.tsx
│   │   │   │   ├── FilterPanel.tsx
│   │   │   │   └── ConfirmDialog.tsx
│   │   │   │
│   │   │   ├── bots/                 # Компоненты для ботов
│   │   │   │   ├── BotCard.tsx
│   │   │   │   ├── BotForm.tsx
│   │   │   │   ├── BotSettings.tsx
│   │   │   │   └── BotStatus.tsx
│   │   │   │
│   │   │   ├── prompts/              # Компоненты для промптов
│   │   │   │   ├── PromptEditor.tsx
│   │   │   │   ├── PromptCard.tsx
│   │   │   │   ├── PromptVersionHistory.tsx
│   │   │   │   ├── PromptDiffViewer.tsx
│   │   │   │   └── ABTestPanel.tsx
│   │   │   │
│   │   │   ├── documents/            # Компоненты для документов
│   │   │   │   ├── DocumentTable.tsx  # ✱ Главный компонент
│   │   │   │   ├── DocumentForm.tsx
│   │   │   │   ├── DocumentUpload.tsx
│   │   │   │   ├── BulkActions.tsx
│   │   │   │   └── DocumentTags.tsx
│   │   │   │
│   │   │   ├── collections/          # Компоненты для коллекций
│   │   │   │   ├── CollectionCard.tsx
│   │   │   │   ├── CollectionStats.tsx
│   │   │   │   └── CollectionManager.tsx
│   │   │   │
│   │   │   └── analytics/            # Компоненты аналитики
│   │   │       ├── DashboardChart.tsx
│   │   │       ├── UsageStats.tsx
│   │   │       ├── TopQueries.tsx
│   │   │       └── DocumentUsage.tsx
│   │   │
│   │   ├── pages/                    # Страницы приложения
│   │   │   ├── auth/
│   │   │   │   ├── LoginPage.tsx
│   │   │   │   └── RegisterPage.tsx
│   │   │   │
│   │   │   ├── dashboard/
│   │   │   │   └── DashboardPage.tsx
│   │   │   │
│   │   │   ├── bots/
│   │   │   │   ├── BotsListPage.tsx
│   │   │   │   ├── BotDetailPage.tsx
│   │   │   │   └── BotCreatePage.tsx
│   │   │   │
│   │   │   ├── prompts/
│   │   │   │   ├── PromptsListPage.tsx
│   │   │   │   ├── PromptDetailPage.tsx
│   │   │   │   └── PromptCreatePage.tsx
│   │   │   │
│   │   │   ├── documents/
│   │   │   │   ├── DocumentsListPage.tsx
│   │   │   │   ├── DocumentDetailPage.tsx
│   │   │   │   └── DocumentImportPage.tsx
│   │   │   │
│   │   │   ├── collections/
│   │   │   │   └── CollectionsPage.tsx
│   │   │   │
│   │   │   ├── analytics/
│   │   │   │   └── AnalyticsPage.tsx
│   │   │   │
│   │   │   └── audit/
│   │   │       └── AuditLogsPage.tsx
│   │   │
│   │   ├── store/                    # Zustand store (1 файл = 1 store)
│   │   │   ├── authStore.ts          # ✱ Аутентификация
│   │   │   ├── botStore.ts           # Боты
│   │   │   ├── promptStore.ts        # Промпты
│   │   │   ├── documentStore.ts      # Документы
│   │   │   ├── collectionStore.ts    # Коллекции
│   │   │   └── uiStore.ts            # UI состояние
│   │   │
│   │   ├── services/                 # API сервисы
│   │   │   ├── api.ts                # ✱ Axios instance
│   │   │   ├── authService.ts
│   │   │   ├── botService.ts
│   │   │   ├── promptService.ts
│   │   │   ├── documentService.ts
│   │   │   ├── collectionService.ts
│   │   │   └── analyticsService.ts
│   │   │
│   │   ├── hooks/                    # Custom hooks
│   │   │   ├── useAuth.ts
│   │   │   ├── useBots.ts
│   │   │   ├── usePrompts.ts
│   │   │   ├── useDocuments.ts
│   │   │   ├── useAnalytics.ts
│   │   │   └── useDebounce.ts
│   │   │
│   │   ├── types/                    # TypeScript типы
│   │   │   ├── auth.ts
│   │   │   ├── bot.ts
│   │   │   ├── prompt.ts
│   │   │   ├── document.ts
│   │   │   ├── collection.ts
│   │   │   └── analytics.ts
│   │   │
│   │   ├── utils/                    # Утилиты
│   │   │   ├── formatters.ts
│   │   │   ├── validators.ts
│   │   │   └── constants.ts
│   │   │
│   │   ├── routes/                   # Роутинг
│   │   │   ├── index.tsx
│   │   │   ├── ProtectedRoute.tsx
│   │   │   └── PublicRoute.tsx
│   │   │
│   │   └── styles/                   # Стили
│   │       ├── globals.css
│   │       └── tailwind.css
│   │
│   ├── package.json
│   ├── tsconfig.json
│   ├── vite.config.ts
│   ├── tailwind.config.js
│   ├── components.json               # Shadcn/ui конфиг
│   └── .env.example
│
├── bot/                              # Telegram Bot (модифицированный)
│   ├── bot.py                        # ✱ Модифицирован для работы с БД
│   ├── rag_service.py                # ✱ Загружает промпты из БД
│   ├── config.py                     # ✱ Расширен для PostgreSQL
│   ├── db_client.py                  # ✱ Новый: клиент для PostgreSQL
│   ├── analytics_logger.py           # ✱ Новый: логирование аналитики
│   ├── event_listener.py             # ✱ Новый: слушатель Redis Pub/Sub
│   └── requirements.txt
│
├── docker/                           # Docker конфигурации
│   ├── docker-compose.yml            # PostgreSQL, Qdrant, Redis
│   ├── backend.Dockerfile
│   ├── frontend.Dockerfile
│   └── bot.Dockerfile
│
├── docs/                             # Документация
│   ├── planning/                     # Документация планирования
│   │   ├── README.md
│   │   ├── OVERVIEW.md
│   │   ├── ARCHITECTURE.md           # Этот файл
│   │   ├── DATABASE.md
│   │   ├── API.md
│   │   ├── IMPLEMENTATION_PLAN.md
│   │   ├── USAGE.md
│   │   └── UI_COMPONENTS.md
│   ├── API.md                        # API документация
│   ├── DATABASE.md                   # Схема БД
│   └── DEPLOYMENT.md                 # Инструкции по деплою
│
├── .gitignore
└── README.md
```

**Легенда:** ✱ = Критически важные файлы

---

## 🏛 Layered Architecture (Слоёная архитектура)

### Принцип разделения ответственности:

```
┌─────────────────────────────────────────────────────────────────┐
│                    PRESENTATION LAYER                            │
│                  (API Routes / Controllers)                      │
│  ┌──────────────────────────────────────────────────────────┐   │
│  │  /api/v1/auth.py   /api/v1/bots.py   /api/v1/prompts.py  │   │
│  │  /api/v1/documents.py   /api/v1/analytics.py             │   │
│  └──────────┬───────────────────────────────────────────────┘   │
└─────────────┼───────────────────────────────────────────────────┘
              │ HTTP Requests/Responses (Pydantic schemas)
              ▼
┌─────────────┼───────────────────────────────────────────────────┐
│             │         BUSINESS LOGIC LAYER                       │
│             │            (Services)                              │
│  ┌──────────▼───────────────────────────────────────────────┐   │
│  │  auth_service.py    bot_service.py    prompt_service.py  │   │
│  │  document_service.py   sync_service.py   qdrant_service  │   │
│  └──────────┬───────────────────────────────────────────────┘   │
└─────────────┼───────────────────────────────────────────────────┘
              │ Business objects (Domain models)
              ▼
┌─────────────┼───────────────────────────────────────────────────┐
│             │         DATA ACCESS LAYER                          │
│             │          (Repositories)                            │
│  ┌──────────▼───────────────────────────────────────────────┐   │
│  │  user_repository.py   bot_repository.py   prompt_repo    │   │
│  │  document_repository.py   analytics_repository.py        │   │
│  └──────────┬───────────────────────────────────────────────┘   │
└─────────────┼───────────────────────────────────────────────────┘
              │ Database queries (SQLAlchemy)
              ▼
┌─────────────┼───────────────────────────────────────────────────┐
│             │              DATA LAYER                            │
│             │              (Models)                              │
│  ┌──────────▼───────────────────────────────────────────────┐   │
│  │  user.py   bot.py   prompt.py   document.py   analytics  │   │
│  └──────────┬───────────────────────────────────────────────┘   │
└─────────────┼───────────────────────────────────────────────────┘
              ▼
        ┌──────────┐
        │PostgreSQL│
        └──────────┘
```

### Преимущества:

- **Separation of Concerns**: каждый слой имеет одну ответственность
- **Testability**: легко тестировать каждый слой изолированно
- **Maintainability**: изменения в одном слое не влияют на другие
- **Reusability**: сервисы и репозитории можно переиспользовать

---

## 🔄 Схема взаимодействия компонентов

```
┌─────────────────────────────────────────────────────────────────┐
│                         FRONTEND (React)                         │
│  ┌──────────┐  ┌──────────┐  ┌──────────┐  ┌──────────┐        │
│  │ Dashboard│  │  Bots    │  │ Prompts  │  │Documents │        │
│  └────┬─────┘  └────┬─────┘  └────┬─────┘  └────┬─────┘        │
│       └─────────────┼─────────────┼─────────────┘               │
│                     │ HTTP/REST   │                             │
└─────────────────────┼─────────────┼─────────────────────────────┘
                      │             │
┌─────────────────────┼─────────────┼─────────────────────────────┐
│                     ▼             ▼                              │
│                  BACKEND (FastAPI)                               │
│  ┌──────────────────────────────────────────────────────────┐   │
│  │                    API Layer (Routers)                    │   │
│  └──────────┬───────────────────────────────────────────────┘   │
│             │                                                    │
│  ┌──────────▼───────────────────────────────────────────────┐   │
│  │              Service Layer (Business Logic)               │   │
│  │  ┌──────────┐  ┌──────────┐  ┌──────────┐  ┌──────────┐ │   │
│  │  │PromptSvc │  │  DocSvc  │  │QdrantSvc │  │ SyncSvc  │ │   │
│  │  └────┬─────┘  └────┬─────┘  └────┬─────┘  └────┬─────┘ │   │
│  └───────┼─────────────┼─────────────┼─────────────┼────────┘   │
│          │             │             │             │            │
│  ┌───────▼─────────────▼─────────────▼─────────────▼────────┐   │
│  │            Repository Layer (Data Access)                 │   │
│  └──────────┬────────────────────────────────────────────────┘   │
│             │                                                    │
└─────────────┼────────────────────────────────────────────────────┘
              │
    ┌─────────┼─────────────┐
    ▼         ▼             ▼
┌──────┐  ┌──────┐      ┌──────┐
│PostgreSQL│  │Qdrant│      │Redis │
│  (БД)  │  │Vector│      │Cache │
└────────┘  │  DB  │      └──────┘
            └──┬───┘          ▲
               │              │
               │ Читает       │ Pub/Sub
               │ промпты      │ события
               │              │
        ┌──────┴──────────────┴───┐
        │     TELEGRAM BOT         │
        │       (bot.py)           │
        │                          │
        │  ┌────────────────────┐  │
        │  │  rag_service.py    │  │
        │  │  db_client.py      │  │
        │  │  analytics_logger  │  │
        │  │  event_listener    │  │
        │  └────────────────────┘  │
        └──────────────────────────┘
```

---

## 🔄 Синхронизация PostgreSQL ↔ Qdrant

### Принцип работы:

**PostgreSQL** = Source of Truth (основные данные документов)
**Qdrant** = Vector Storage (embeddings для поиска)

### Создание документа:

```
User в Frontend
     ↓
POST /api/v1/documents
     ↓
DocumentService.create()
     ├─→ 1. Создать запись в PostgreSQL (documents table)
     ├─→ 2. SyncService.sync_document_to_qdrant()
     │      ├─→ 2.1. Создать embedding через OpenAI
     │      ├─→ 2.2. Создать точку в Qdrant с payload
     │      └─→ 2.3. Сохранить qdrant_point_id в PostgreSQL
     └─→ 3. Установить is_synced = true
```

### Обновление документа:

```
User в Frontend
     ↓
PUT /api/v1/documents/{id}
     ↓
DocumentService.update()
     ├─→ 1. Обновить запись в PostgreSQL
     ├─→ 2. SyncService.update_document_in_qdrant()
     │      ├─→ 2.1. Создать новый embedding
     │      ├─→ 2.2. Обновить точку в Qdrant (upsert)
     │      └─→ 2.3. Обновить last_sync_at в PostgreSQL
     └─→ 3. is_synced остаётся true
```

### Удаление документа:

```
User в Frontend
     ↓
DELETE /api/v1/documents/{id}
     ↓
DocumentService.delete()
     ├─→ 1. Удалить точку из Qdrant (по qdrant_point_id)
     └─→ 2. Удалить запись из PostgreSQL (CASCADE)
```

### Массовая синхронизация:

```
POST /api/v1/documents/sync-all
     ↓
SyncService.bulk_sync_documents()
     └─→ Для каждого документа в коллекции:
         ├─→ Если is_synced = false:
         │   └─→ sync_document_to_qdrant()
         └─→ Если is_synced = true но qdrant_point_id отсутствует:
             └─→ sync_document_to_qdrant()
```

---

## 🔔 Обновление промптов без перезапуска бота (Redis Pub/Sub)

### Проблема:

Как обновить системный промпт в боте без перезапуска процесса?

### Решение через Redis Pub/Sub:

```
┌────────────────────────────────────────────────────────────┐
│                     ADMIN PANEL                             │
│                                                             │
│  User активирует новый промпт в UI                          │
│         ↓                                                   │
│  PUT /api/v1/prompts/{id}/activate                          │
│         ↓                                                   │
│  PromptService.activate_prompt()                            │
│         ├─→ 1. Деактивировать старые промпты бота          │
│         ├─→ 2. Активировать новый промпт (is_active=True)  │
│         └─→ 3. Опубликовать событие в Redis:               │
│                                                             │
│             redis.publish(                                  │
│               f"bot:{bot_id}:prompt_updated",               │
│               json.dumps({"event": "prompt_updated"})       │
│             )                                               │
└─────────────────────────┬───────────────────────────────────┘
                          │
                          │ Redis Pub/Sub
                          │ Channel: bot:{bot_id}:prompt_updated
                          ▼
┌─────────────────────────┴───────────────────────────────────┐
│                    TELEGRAM BOT                              │
│                                                              │
│  event_listener.py (фоновая задача):                         │
│         ┌────────────────────────────────────────┐           │
│         │ async def listen_for_updates():        │           │
│         │   pubsub = redis.pubsub()              │           │
│         │   await pubsub.subscribe(              │           │
│         │     f"bot:{bot_id}:prompt_updated"     │           │
│         │   )                                    │           │
│         │                                        │           │
│         │   async for message in pubsub.listen():│           │
│         │     if message["type"] == "message":   │           │
│         │       rag_service.reload_prompt()      │           │
│         └────────────────────────────────────────┘           │
│                          │                                   │
│                          ▼                                   │
│  rag_service.reload_prompt():                                │
│         ├─→ 1. Получить активный промпт из PostgreSQL       │
│         ├─→ 2. Обновить self.system_prompt                  │
│         └─→ 3. Пересоздать prompt template                  │
│                                                              │
│  БОТ ПРОДОЛЖАЕТ РАБОТАТЬ С НОВЫМ ПРОМПТОМ!                   │
└──────────────────────────────────────────────────────────────┘
```

### Преимущества:

✅ Нет downtime (бот не перезапускается)
✅ Instant update (обновление за миллисекунды)
✅ Масштабируемо (можно подписать несколько инстансов бота)

---

## 📊 Логирование аналитики из бота в PostgreSQL

### Схема работы:

```
Telegram User отправляет сообщение
     ↓
bot.py → handle_message()
     ↓
rag_service.process_message()
     ├─→ 1. Засечь start_time
     ├─→ 2. Поиск документов в Qdrant (similarity_search)
     ├─→ 3. Генерация ответа через LLM
     ├─→ 4. Вычислить response_time_ms
     └─→ 5. analytics_logger.log_query()
            ├─→ 5.1. INSERT в таблицу analytics:
            │        - bot_id, telegram_user_id, query
            │        - found_documents_count, top_document_ids
            │        - prompt_id, response_time_ms
            │        - is_successful, tool_called
            │
            ├─→ 5.2. INSERT в таблицу document_usage (для каждого найденного документа):
            │        - document_id, analytics_id
            │        - similarity_score, rank_position
            │
            └─→ 5.3. UPDATE в таблице documents:
                     - usage_count += 1
                     - last_used_at = NOW()
```

### Использование asyncpg:

```python
# bot/analytics_logger.py

import asyncpg

class AnalyticsLogger:
    def __init__(self, database_url: str):
        self.pool = None

    async def connect(self):
        self.pool = await asyncpg.create_pool(self.database_url)

    async def log_query(
        self,
        bot_id: str,
        telegram_user_id: int,
        query: str,
        found_documents: list,
        prompt_id: str,
        response_time_ms: int,
        # ...
    ):
        async with self.pool.acquire() as conn:
            # Вставка в analytics
            analytics_id = await conn.fetchval(
                "INSERT INTO analytics (...) VALUES (...) RETURNING id",
                bot_id, telegram_user_id, query, ...
            )

            # Вставка в document_usage
            for doc in found_documents:
                await conn.execute(
                    "INSERT INTO document_usage (...) VALUES (...)",
                    doc.id, analytics_id, ...
                )

            # Обновление usage_count
            for doc in found_documents:
                await conn.execute(
                    "UPDATE documents SET usage_count = usage_count + 1 WHERE id = $1",
                    doc.id
                )
```

---

## 🎯 Clean Architecture Principles

### 1. Dependency Injection через FastAPI Depends

```python
# api/v1/documents.py

from fastapi import APIRouter, Depends
from services.document_service import DocumentService
from repositories.document_repository import DocumentRepository

router = APIRouter()

def get_document_repository() -> DocumentRepository:
    """Dependency для репозитория"""
    return DocumentRepository(session=get_db_session())

def get_document_service(
    repo: DocumentRepository = Depends(get_document_repository)
) -> DocumentService:
    """Dependency для сервиса"""
    return DocumentService(repository=repo)

@router.post("/documents")
async def create_document(
    data: DocumentCreate,
    service: DocumentService = Depends(get_document_service)
):
    return await service.create(data)
```

### 2. Repository Pattern для абстракции БД

```python
# repositories/base.py

from typing import Generic, TypeVar, Type
from sqlalchemy.ext.asyncio import AsyncSession

ModelType = TypeVar("ModelType")

class BaseRepository(Generic[ModelType]):
    def __init__(self, model: Type[ModelType], session: AsyncSession):
        self.model = model
        self.session = session

    async def get(self, id: UUID) -> ModelType:
        result = await self.session.execute(
            select(self.model).where(self.model.id == id)
        )
        return result.scalar_one_or_none()

    async def create(self, data: dict) -> ModelType:
        instance = self.model(**data)
        self.session.add(instance)
        await self.session.commit()
        await self.session.refresh(instance)
        return instance

    # ... update, delete, list, etc.
```

### 3. Service Layer для бизнес-логики

```python
# services/document_service.py

class DocumentService:
    def __init__(
        self,
        repository: DocumentRepository,
        sync_service: SyncService,
        audit_service: AuditService
    ):
        self.repo = repository
        self.sync = sync_service
        self.audit = audit_service

    async def create(self, data: DocumentCreate, user_id: UUID) -> Document:
        # 1. Создать в PostgreSQL
        document = await self.repo.create(data.dict())

        # 2. Синхронизировать с Qdrant
        await self.sync.sync_document_to_qdrant(document)

        # 3. Залогировать действие
        await self.audit.log_action(
            user_id=user_id,
            action="create",
            entity_type="document",
            entity_id=document.id
        )

        return document
```

### 4. Pydantic схемы для валидации

```python
# schemas/document.py

from pydantic import BaseModel, Field
from typing import List, Optional
from uuid import UUID
from datetime import datetime

class DocumentCreate(BaseModel):
    """Схема для создания документа"""
    title: Optional[str] = None
    content: str = Field(..., min_length=1, max_length=100000)
    category: Optional[str] = None
    tags: List[str] = []
    collection_id: UUID

class DocumentUpdate(BaseModel):
    """Схема для обновления документа (создаёт новую версию)"""
    title: Optional[str] = None
    content: Optional[str] = None
    category: Optional[str] = None
    tags: Optional[List[str]] = None
    change_description: Optional[str] = None  # Описание изменений

class DocumentResponse(BaseModel):
    """Схема для ответа API"""
    id: UUID
    title: Optional[str]
    content: str
    category: Optional[str]
    tags: List[str]
    collection_id: UUID
    version: int
    is_active: bool
    parent_version_id: Optional[UUID]
    is_synced: bool
    usage_count: int
    created_at: datetime
    updated_at: datetime

    class Config:
        from_attributes = True  # Pydantic V2

class DocumentVersionResponse(BaseModel):
    """Схема для ответа истории версий"""
    id: UUID
    document_id: UUID
    version: int
    title: Optional[str]
    content: str
    category: Optional[str]
    tags: List[str]
    change_description: Optional[str]
    created_by: Optional[UUID]
    created_at: datetime

    class Config:
        from_attributes = True
```

---

## 📝 Критически важные файлы

### Backend (5 ключевых файлов):

1. **`backend/app/models/document.py`**

   - Модель документа с связями к коллекции
   - Поле `qdrant_point_id` для связи с Qdrant
   - Поля `is_synced`, `usage_count`
   - **Версионирование**: `version`, `is_active`, `parent_version_id`
   - При обновлении создаётся новая версия, старая копируется в `document_versions`

2. **`backend/app/models/document_version.py`**

   - История версий документов
   - Хранит все предыдущие версии для аудита и отката
   - Связь с `documents` через `document_id`

3. **`backend/app/services/sync_service.py`**

   - Центральная логика синхронизации PostgreSQL ↔ Qdrant
   - `sync_document_to_qdrant()`, `update_document_in_qdrant()`
   - Обработка ошибок синхронизации
   - **Важно**: Синхронизируется только активная версия документа

4. **`backend/app/services/document_service.py`**

   - Управление документами с версионированием
   - `update_document()` - создание новых версий
   - `get_document_versions()`, `compare_versions()`, `rollback_to_version()`
   - Интеграция с `sync_service` для синхронизации с Qdrant

5. **`backend/app/services/prompt_service.py`**

   - Управление промптами с версионированием
   - `activate_prompt()` с публикацией в Redis
   - Создание новых версий при обновлении

6. **`backend/app/services/qdrant_service.py`**

   - Интеграция с Qdrant API
   - `create_collection()`, `upsert_point()`, `delete_point()`
   - Обработка ошибок Qdrant

7. **`backend/app/api/v1/documents.py`**
   - API эндпоинты для документов
   - Импорт/экспорт CSV/JSON
   - Массовые операции
   - **Версионирование**: `/versions`, `/diff`, `/rollback`

### Frontend (6 ключевых файлов):

1. **`frontend/src/components/documents/DocumentTable.tsx`**

   - Главная таблица документов
   - Массовые операции (bulk select, delete)
   - Интеграция с documentService

2. **`frontend/src/components/documents/DocumentVersionHistory.tsx`**

   - История версий документов
   - Просмотр изменений между версиями
   - Откат на предыдущие версии

3. **`frontend/src/components/documents/DocumentDiffViewer.tsx`**

   - Визуальное сравнение версий документов
   - Подсветка изменений (добавления/удаления)
   - Интеграция с react-diff-viewer или аналогом

4. **`frontend/src/components/prompts/PromptEditor.tsx`**

   - Редактор промптов
   - Версионирование
   - Активация версий

5. **`frontend/src/store/authStore.ts`**

   - Управление аутентификацией
   - Хранение JWT токенов
   - Обновление токенов

6. **`frontend/src/services/api.ts`**
   - Axios instance с interceptors
   - Автоматическое добавление JWT токенов
   - Обработка 401/403 ошибок

### Bot (4 ключевых файла):

1. **`bot/rag_service.py`**

   - Модифицированный RAG сервис
   - Загрузка промптов из БД
   - Интеграция с analytics_logger

2. **`bot/db_client.py`**

   - Клиент для PostgreSQL
   - `get_active_prompt()`, `get_bot_config()`
   - Connection pooling

3. **`bot/analytics_logger.py`**

   - Логирование аналитики в PostgreSQL
   - Асинхронная запись через asyncpg
   - Обновление usage_count

4. **`bot/event_listener.py`**
   - Слушатель Redis Pub/Sub
   - Обработка событий `prompt_updated`
   - Вызов `reload_prompt()`

---

**Дата создания**: 2025-12-15
**Версия**: 1.0
