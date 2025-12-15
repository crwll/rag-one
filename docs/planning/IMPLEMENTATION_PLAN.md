# План реализации Chait по этапам

## 📊 Общая оценка

- **Всего этапов**: 6
- **Время (1 разработчик)**: 17-25 дней (~4-5 недель)
- **Время (команда 2 человека)**: 12-17 дней (~2-3 недели)

## 🏗️ Архитектура изоляции данных

**User (Админ)** → **Bot** → **Collection** → **Documents**

- Один админ создает несколько ботов (multi-tenancy)
- Каждый бот привязан к одной коллекции в Qdrant
- Все Telegram пользователи бота используют одну базу знаний

---

## 🚀 ЭТАП 1: ИНФРАСТРУКТУРА (1-2 дня)

### Блок 1.1: Настройка окружения (2-3 часа)

- [ ] Создать структуру папок проекта (backend, frontend, bot, docker, docs)
- [ ] Настроить Git репозиторий
- [ ] Создать .gitignore для Python, Node.js, env файлов
- [ ] Написать основной README.md с описанием проекта

**Результат**: Базовая структура проекта готова

---

### Блок 1.2: Инициализация Backend (3-4 часа)

- [ ] Создать виртуальное окружение Python: `python -m venv venv`
- [ ] Установить зависимости:
  ```bash
  pip install fastapi uvicorn sqlalchemy alembic asyncpg
  pip install pydantic pydantic-settings python-jose passlib
  pip install qdrant-client openai langchain
  ```
- [ ] Создать `backend/app/main.py` с базовым FastAPI приложением
- [ ] Настроить CORS middleware
- [ ] Создать `backend/app/core/config.py` с Pydantic Settings
- [ ] Создать `backend/.env.example`

**Результат**: Backend запускается на http://localhost:8000

---

### Блок 1.3: Инициализация Frontend (3-4 часа)

- [ ] Создать Vite + React проект:
  ```bash
  npm create vite@latest frontend -- --template react
  ```
- [ ] Установить зависимости:
  ```bash
  npm install react-router-dom zustand axios
  npm install -D tailwindcss postcss autoprefixer
  npm install date-fns
  ```
- [ ] Инициализировать Tailwind CSS: `npx tailwindcss init -p`
- [ ] Инициализировать Shadcn/ui: `npx shadcn@latest init`
- [ ] Создать базовую структуру папок (components, pages, store, services)
- [ ] Создать `frontend/.env.example`

**Результат**: Frontend запускается на http://localhost:5173

---

### Блок 1.4: База данных (1-2 часа)

**Для локальной разработки** (все сервисы уже запущены локально):

- [ ] Проверить подключение к PostgreSQL (localhost:5433)
- [ ] Проверить подключение к Redis (localhost:6379)
- [ ] Проверить подключение к Qdrant (http://127.0.0.1:6333)
- [ ] Создать базу данных для проекта: `CREATE DATABASE chait;`

**Для production** (опционально, пока не используем):

- [ ] Создать `docker/docker-compose.yml` с PostgreSQL, Qdrant, Redis
- [ ] Подготовить конфигурацию для деплоя (будет использоваться позже)

**Настройка миграций**:

- [ ] Инициализировать Alembic в backend:
  ```bash
  cd backend
  alembic init alembic
  ```
- [ ] Настроить `alembic.ini` и `alembic/env.py`
- [ ] Создать базовые модели (users, bots)
- [ ] Создать первую миграцию: `alembic revision --autogenerate -m "Initial"`
- [ ] Применить миграции: `alembic upgrade head`

**Результат**: PostgreSQL готов, миграции работают

---

## 💾 ЭТАП 2: BACKEND (5-7 дней)

### Блок 2.1: Модели и схемы (1 день)

- [ ] Создать SQLAlchemy модели:

  - [ ] `models/user.py`
  - [ ] `models/bot.py`
  - [ ] `models/collection.py`
  - [ ] `models/prompt.py`
  - [ ] `models/prompt_version.py`
  - [ ] `models/document.py` (с полями version, parent_version_id)
  - [ ] `models/document_version.py` (история версий документов)
  - [ ] `models/analytics.py`
  - [ ] `models/document_usage.py`
  - [ ] `models/audit_log.py`
  - [ ] `models/ab_test.py`

- [ ] Создать Pydantic схемы для каждой модели:

  - [ ] `schemas/user.py` (UserCreate, UserUpdate, UserResponse)
  - [ ] `schemas/bot.py`
  - [ ] `schemas/prompt.py` (с версионированием)
  - [ ] `schemas/document.py` (DocumentCreate, DocumentUpdate, DocumentResponse, DocumentVersion)
  - [ ] `schemas/collection.py`
  - [ ] `schemas/analytics.py`
  - [ ] `schemas/auth.py` (Token, Login, Register)
  - [ ] `schemas/common.py` (PaginatedResponse)

- [ ] Создать миграцию: `alembic revision --autogenerate -m "Add all models"`
- [ ] Применить миграции: `alembic upgrade head`

**Результат**: Все таблицы созданы в PostgreSQL

---

### Блок 2.2: Аутентификация (1 день)

- [ ] Реализовать `core/security.py`:

  - [ ] Функция `hash_password()` (bcrypt)
  - [ ] Функция `verify_password()`
  - [ ] Функция `create_access_token()` (JWT)
  - [ ] Функция `create_refresh_token()`

- [ ] Создать `services/auth_service.py`:

  - [ ] `register()` - регистрация нового пользователя
  - [ ] `login()` - вход, возврат JWT токенов
  - [ ] `refresh_token()` - обновление access token
  - [ ] `get_current_user()` - получение пользователя из токена

- [ ] Создать `api/v1/auth.py`:

  - [ ] `POST /register`
  - [ ] `POST /login`
  - [ ] `POST /refresh`
  - [ ] `GET /me`
  - [ ] `PUT /me`
  - [ ] `PUT /change-password`

- [ ] Создать dependencies:
  - [ ] `get_current_user` - dependency для получения пользователя из JWT
  - [ ] `require_role(role)` - dependency для проверки роли

**Результат**: Аутентификация работает, можно регистрироваться и входить

---

### Блок 2.3: Репозитории (1 день)

- [ ] Создать `repositories/base.py` с базовым CRUD:

  - [ ] `get(id)` - получить по ID
  - [ ] `list(skip, limit, filters)` - список с пагинацией
  - [ ] `create(data)` - создать
  - [ ] `update(id, data)` - обновить
  - [ ] `delete(id)` - удалить

- [ ] Создать репозитории для каждой сущности:
  - [ ] `repositories/user_repository.py`
  - [ ] `repositories/bot_repository.py`
  - [ ] `repositories/prompt_repository.py` + `get_active_prompt(bot_id)`
  - [ ] `repositories/document_repository.py` + `get_by_collection(collection_id)`
  - [ ] `repositories/collection_repository.py`
  - [ ] `repositories/analytics_repository.py` + методы статистики
  - [ ] `repositories/audit_repository.py`

**Результат**: Все репозитории готовы, CRUD работает

---

### Блок 2.4: Сервисы - Часть 1 (1 день)

- [ ] `services/bot_service.py`:

  - [ ] `create_bot()`, `update_bot()`, `delete_bot()`
  - [ ] `get_bot_stats()` - статистика по боту

- [ ] `services/prompt_service.py`:

  - [ ] `create_prompt()`, `update_prompt()` (создаёт новую версию)
  - [ ] `activate_prompt()` - активация + публикация в Redis
  - [ ] `get_prompt_versions()` - история версий
  - [ ] `get_prompt_diff()` - сравнение версий
  - [ ] `rollback_prompt()` - откат на версию

- [ ] `services/collection_service.py`:

  - [ ] `create_collection()` - создаёт в PostgreSQL + Qdrant
  - [ ] `delete_collection()` - удаляет из Qdrant + PostgreSQL
  - [ ] `get_collection_stats()` - статистика

- [ ] `services/audit_service.py`:
  - [ ] `log_action()` - логирование действия

**Результат**: Основные бизнес-сервисы работают

---

### Блок 2.5: Сервисы - Часть 2 (1 день)

- [ ] `services/qdrant_service.py`:

  - [ ] `create_collection()` - создание коллекции в Qdrant
  - [ ] `upsert_point()` - добавление/обновление точки
  - [ ] `delete_point()` - удаление точки
  - [ ] `search()` - поиск похожих векторов
  - [ ] `get_collection_info()` - информация о коллекции

- [ ] `services/document_service.py`:

  - [ ] `create_document()` - создание + синхронизация
  - [ ] `update_document()` - обновление + версионирование + синхронизация
  - [ ] `delete_document()` - удаление из Qdrant + PostgreSQL
  - [ ] `get_document_versions()` - история версий документа
  - [ ] `compare_versions()` - сравнение двух версий
  - [ ] `rollback_to_version()` - откат на версию
  - [ ] `bulk_create()`, `bulk_delete()`
  - [ ] `import_from_csv()`, `export_to_csv()`

- [ ] `services/sync_service.py`:

  - [ ] `sync_document_to_qdrant()` - создание embedding + upsert
  - [ ] `update_document_in_qdrant()` - обновление точки
  - [ ] `delete_document_from_qdrant()` - удаление точки
  - [ ] `bulk_sync_documents()` - массовая синхронизация

- [ ] `utils/embeddings.py`:
  - [ ] `create_embedding(text)` - вызов OpenAI API

**Результат**: Синхронизация с Qdrant работает

---

### Блок 2.6: API Роутеры - Часть 1 (1 день)

- [ ] `api/v1/users.py` (только для admin):

  - [ ] `GET /users` - список пользователей
  - [ ] `GET /users/{id}` - получить пользователя
  - [ ] `POST /users` - создать пользователя
  - [ ] `PUT /users/{id}` - обновить
  - [ ] `DELETE /users/{id}` - удалить
  - [ ] `PUT /users/{id}/role` - изменить роль

- [ ] `api/v1/bots.py`:

  - [ ] `GET /bots` - список ботов
  - [ ] `GET /bots/{id}` - получить бота
  - [ ] `POST /bots` - создать бота
  - [ ] `PUT /bots/{id}` - обновить
  - [ ] `DELETE /bots/{id}` - удалить
  - [ ] `PUT /bots/{id}/activate` - активировать/деактивировать
  - [ ] `GET /bots/{id}/stats` - статистика

- [ ] `api/v1/collections.py`:

  - [ ] `GET /collections`
  - [ ] `GET /collections/{id}`
  - [ ] `POST /collections` - создаёт в Qdrant
  - [ ] `PUT /collections/{id}`
  - [ ] `DELETE /collections/{id}` - удаляет из Qdrant
  - [ ] `GET /collections/{id}/stats`
  - [ ] `POST /collections/{id}/sync` - синхронизация

- [ ] Зарегистрировать роутеры в `main.py`

**Результат**: API для users, bots, collections работает

---

### Блок 2.7: API Роутеры - Часть 2 (1 день)

- [ ] `api/v1/prompts.py`:

  - [ ] `GET /prompts?bot_id=...` - список промптов бота
  - [ ] `GET /prompts/{id}`
  - [ ] `POST /prompts`
  - [ ] `PUT /prompts/{id}` - создаёт новую версию
  - [ ] `DELETE /prompts/{id}`
  - [ ] `GET /prompts/{id}/versions` - история
  - [ ] `POST /prompts/{id}/activate` - активация
  - [ ] `GET /prompts/{id}/diff?v1=1&v2=2` - сравнение
  - [ ] `POST /prompts/{id}/rollback?version=3` - откат

- [ ] `api/v1/documents.py`:

  - [ ] `GET /documents?collection_id=...` - список активных документов
  - [ ] `GET /documents/{id}` - получить документ
  - [ ] `POST /documents` - создание + синхронизация
  - [ ] `PUT /documents/{id}` - обновление + версионирование + синхронизация
  - [ ] `DELETE /documents/{id}` - удаление из Qdrant
  - [ ] `GET /documents/{id}/versions` - история версий
  - [ ] `GET /documents/{id}/diff?v1=1&v2=2` - сравнение версий
  - [ ] `POST /documents/{id}/rollback?version=3` - откат на версию
  - [ ] `POST /documents/bulk-create`
  - [ ] `POST /documents/bulk-delete`
  - [ ] `POST /documents/import/csv` - импорт CSV
  - [ ] `POST /documents/import/json` - импорт JSON
  - [ ] `GET /documents/export/csv` - экспорт CSV
  - [ ] `GET /documents/export/json` - экспорт JSON
  - [ ] `GET /documents/search?q=...` - поиск
  - [ ] `POST /documents/{id}/sync` - ручная синхронизация
  - [ ] `POST /documents/sync-all` - синхронизация всех

- [ ] `api/v1/analytics.py`:

  - [ ] `GET /analytics/dashboard` - общая статистика
  - [ ] `GET /analytics/bots/{bot_id}` - статистика по боту
  - [ ] `GET /analytics/queries` - история запросов
  - [ ] `GET /analytics/top-queries` - топ запросов
  - [ ] `GET /analytics/top-documents` - топ документов

- [ ] `api/v1/audit.py`:
  - [ ] `GET /audit` - список логов

**Результат**: Все API эндпоинты работают

---

### Блок 2.8: A/B тестирование (опционально, 1 день)

- [ ] `services/ab_test_service.py`:

  - [ ] `create_ab_test()`
  - [ ] `start_ab_test()`
  - [ ] `stop_ab_test()`
  - [ ] `get_ab_test_stats()`

- [ ] `api/v1/ab_tests.py`:

  - [ ] `GET /ab-tests`
  - [ ] `POST /ab-tests`
  - [ ] `POST /ab-tests/{id}/start`
  - [ ] `POST /ab-tests/{id}/stop`
  - [ ] `GET /ab-tests/{id}/stats`

- [ ] Настроить Redis для кеширования

**Результат**: A/B тестирование работает

---

## 🎨 ЭТАП 3: FRONTEND (5-7 дней)

### Блок 3.1: Shadcn/ui компоненты (0.5 дня)

Установить все необходимые компоненты:

```bash
npx shadcn@latest add button input card dialog table
npx shadcn@latest add dropdown-menu toast tabs select
npx shadcn@latest add textarea badge checkbox switch label
npx shadcn@latest add alert skeleton progress chart
npx shadcn@latest add accordion tooltip popover
```

**Результат**: Все UI компоненты установлены

---

### Блок 3.2: Базовая инфраструктура (1 день)

- [ ] `services/api.js` - Axios instance:

  - [ ] Создать instance с baseURL
  - [ ] Добавить request interceptor (добавление JWT токена)
  - [ ] Добавить response interceptor (обработка 401/403)

- [ ] Создать все API сервисы:

  - [ ] `services/authService.js` (login, register, refresh, me)
  - [ ] `services/botService.js` (CRUD, stats)
  - [ ] `services/promptService.js` (CRUD, versions, activate, diff, rollback)
  - [ ] `services/documentService.js` (CRUD, versions, diff, rollback, import/export)
  - [ ] `services/collectionService.js` (CRUD, sync)
  - [ ] `services/analyticsService.js` (dashboard, stats)

- [ ] Создать Zustand stores:

  - [ ] `store/authStore.js` (user, token, login, logout)
  - [ ] `store/botStore.js` (bots, fetchBots, createBot, etc.)
  - [ ] `store/promptStore.js`
  - [ ] `store/documentStore.js`
  - [ ] `store/collectionStore.js`
  - [ ] `store/uiStore.js` (loading, errors, notifications)

- [ ] Создать custom hooks:
  - [ ] `hooks/useAuth.js`
  - [ ] `hooks/useBots.js`
  - [ ] `hooks/usePrompts.js`
  - [ ] `hooks/useDocuments.js`
  - [ ] `hooks/useDebounce.js`

**Результат**: Базовая инфраструктура frontend готова

---

### Блок 3.3: Аутентификация и лейаут (1 день)

- [ ] `pages/auth/LoginPage.jsx` - страница входа
- [ ] `pages/auth/RegisterPage.jsx` - страница регистрации
- [ ] Реализовать логику в `authStore.js`
- [ ] `components/layout/Sidebar.jsx` - боковая панель навигации
- [ ] `components/layout/Header.jsx` - верхняя панель (user menu)
- [ ] `components/layout/MainLayout.jsx` - основной layout
- [ ] `routes/ProtectedRoute.jsx` - защищённые маршруты
- [ ] `routes/PublicRoute.jsx` - публичные маршруты
- [ ] Настроить react-router-dom в `routes/index.jsx`

**Результат**: Аутентификация работает, layout готов

---

### Блок 3.4: Страницы управления ботами (1 день)

- [ ] `pages/bots/BotsListPage.jsx` - список ботов
- [ ] `pages/bots/BotDetailPage.jsx` - детали бота
- [ ] `pages/bots/BotCreatePage.jsx` - создание/редактирование
- [ ] `components/bots/BotCard.jsx` - карточка бота
- [ ] `components/bots/BotForm.jsx` - форма бота
- [ ] `components/bots/BotSettings.jsx` - настройки
- [ ] `components/bots/BotStatus.jsx` - статус (active/inactive)
- [ ] Реализовать CRUD операции через botService

**Результат**: Управление ботами работает

---

### Блок 3.5: Страницы управления промптами (1.5 дня)

- [ ] `pages/prompts/PromptsListPage.jsx` - список промптов
- [ ] `pages/prompts/PromptDetailPage.jsx` - детали промпта
- [ ] `pages/prompts/PromptCreatePage.jsx` - создание
- [ ] `components/prompts/PromptEditor.jsx` - редактор (Monaco Editor или textarea)
- [ ] `components/prompts/PromptCard.jsx` - карточка промпта
- [ ] `components/prompts/PromptVersionHistory.jsx` - история версий
- [ ] `components/prompts/PromptDiffViewer.jsx` - сравнение версий
- [ ] `components/prompts/ABTestPanel.jsx` - A/B тестирование
- [ ] Реализовать версионирование и активацию

**Результат**: Управление промптами с версионированием работает

---

### Блок 3.6: Страницы управления документами (1.5 дня)

- [ ] `pages/documents/DocumentsListPage.jsx` - список активных документов
- [ ] `pages/documents/DocumentDetailPage.jsx` - детали документа
- [ ] `pages/documents/DocumentImportPage.jsx` - импорт
- [ ] `components/documents/DocumentTable.jsx` - таблица документов
- [ ] `components/documents/DocumentForm.jsx` - форма создания/редактирования
- [ ] `components/documents/DocumentUpload.jsx` - drag & drop загрузка
- [ ] `components/documents/DocumentVersionHistory.jsx` - история версий
- [ ] `components/documents/DocumentDiffViewer.jsx` - сравнение версий
- [ ] `components/documents/BulkActions.jsx` - массовые операции
- [ ] `components/documents/DocumentTags.jsx` - управление тегами
- [ ] Реализовать поиск, фильтрацию, импорт/экспорт
- [ ] Реализовать версионирование: просмотр истории, сравнение, откат

**Результат**: Управление документами с версионированием работает

---

### Блок 3.7: Коллекции и аналитика (1 день)

- [ ] `pages/collections/CollectionsPage.jsx` - управление коллекциями
- [ ] `components/collections/CollectionCard.jsx`
- [ ] `components/collections/CollectionStats.jsx`
- [ ] `components/collections/CollectionManager.jsx`
- [ ] `pages/dashboard/DashboardPage.jsx` - главная страница
- [ ] `pages/analytics/AnalyticsPage.jsx` - детальная аналитика
- [ ] `components/analytics/DashboardChart.jsx` - графики
- [ ] `components/analytics/UsageStats.jsx` - карточки статистики
- [ ] `components/analytics/TopQueries.jsx` - топ запросов
- [ ] `components/analytics/DocumentUsage.jsx` - использование документов
- [ ] Интегрировать recharts для графиков

**Результат**: Dashboard и аналитика работают

---

### Блок 3.8: Дополнительные страницы (0.5 дня)

- [ ] `pages/audit/AuditLogsPage.jsx` - просмотр логов
- [ ] `components/common/Pagination.jsx`
- [ ] `components/common/SearchBar.jsx`
- [ ] `components/common/FilterPanel.jsx`
- [ ] `components/common/ConfirmDialog.jsx`
- [ ] `components/common/ErrorBoundary.jsx`
- [ ] `components/common/Loader.jsx`

**Результат**: Все вспомогательные компоненты готовы

---

### Блок 3.9: UI/UX доработка (1 день)

- [ ] Добавить toast notifications для всех операций (success, error)
- [ ] Реализовать подтверждение удаления через ConfirmDialog
- [ ] Добавить skeleton loaders для loading states
- [ ] Оптимизация производительности (React.memo, useMemo, useCallback)
- [ ] Адаптивная вёрстка для мобильных устройств
- [ ] Доработать стили, spacing, colors
- [ ] Добавить темную тему (опционально)

**Результат**: Полированный UI готов к использованию

---

## 🤖 ЭТАП 4: ИНТЕГРАЦИЯ С БОТОМ (2-3 дня)

### Блок 4.1: Рефакторинг бота (1 день)

- [ ] Переместить текущий код в `bot/` директорию
- [ ] Создать `bot/db_client.py`:

  - [ ] `get_active_prompt(bot_id)` - получение промпта из PostgreSQL
  - [ ] `get_bot_config(bot_id)` - получение конфигурации

- [ ] Модифицировать `bot/config.py`:

  - [ ] Добавить `DATABASE_URL`
  - [ ] Добавить `BOT_ID` (UUID бота)
  - [ ] Добавить `REDIS_URL`

- [ ] Модифицировать `bot/rag_service.py`:
  - [ ] В `__init__` загружать промпт из БД через `get_active_prompt()`
  - [ ] Загружать конфигурацию через `get_bot_config()`
  - [ ] Использовать `collection_name` из конфига
  - [ ] Добавить метод `reload_prompt()` для перезагрузки

**Результат**: Бот читает промпты из БД

---

### Блок 4.2: Система уведомлений (1 день)

- [ ] Настроить Redis в docker-compose.yml
- [ ] Backend: добавить публикацию событий в `prompt_service.py`:

  ```python
  await redis.publish(
      f"bot:{bot_id}:prompt_updated",
      json.dumps({"event": "prompt_updated"})
  )
  ```

- [ ] Создать `bot/event_listener.py`:

  ```python
  async def listen_for_updates(bot_id, rag_service):
      pubsub = redis.pubsub()
      await pubsub.subscribe(f"bot:{bot_id}:prompt_updated")
      async for message in pubsub.listen():
          rag_service.reload_prompt()
  ```

- [ ] Интегрировать в `bot/bot.py`:

  ```python
  asyncio.create_task(listen_for_updates(BOT_ID, rag_service))
  ```

- [ ] Протестировать: обновить промпт в админке → бот получает уведомление

**Результат**: Обновление промптов без перезапуска работает

---

### Блок 4.3: Логирование аналитики (1 день)

- [ ] Создать `bot/analytics_logger.py`:

  - [ ] Инициализация asyncpg pool
  - [ ] Метод `log_query()` - запись в analytics
  - [ ] Запись в document_usage
  - [ ] Обновление usage_count

- [ ] Интегрировать в `bot/rag_service.py`:

  ```python
  async def process_message(user_id, message):
      start_time = time.time()
      docs = await self.vector_store.similarity_search(...)
      response = await self.agent_executor.ainvoke(...)
      response_time = int((time.time() - start_time) * 1000)

      await self.analytics.log_query(
          bot_id=self.bot_id,
          telegram_user_id=user_id,
          query=message,
          found_documents=docs,
          response_time_ms=response_time,
          ...
      )
  ```

- [ ] Протестировать: отправить сообщение боту → проверить запись в analytics

**Результат**: Аналитика логируется в PostgreSQL

---

### Блок 4.4: Multi-tenancy (опционально, 1 день)

- [ ] Добавить переменную `BOT_ID` в .env
- [ ] Модифицировать бота для работы с разными BOT_ID
- [ ] Создать несколько ботов в админке
- [ ] Запустить несколько инстансов бота с разными BOT_ID
- [ ] Протестировать работу нескольких ботов одновременно

**Результат**: Поддержка нескольких ботов работает

---

## 📊 ЭТАП 5: АНАЛИТИКА И МЕТРИКИ (2-3 дня)

### Блок 5.1: Backend аналитики (1 день)

- [ ] `services/analytics_service.py`:

  - [ ] `get_dashboard_stats()` - общая статистика
  - [ ] `get_bot_stats(bot_id)` - статистика по боту
  - [ ] `get_top_queries(bot_id, limit)` - топ запросов
  - [ ] `get_top_documents(collection_id, limit)` - топ документов
  - [ ] `get_response_times(bot_id, period)` - график времени ответа
  - [ ] `get_error_rate(bot_id, period)` - статистика ошибок
  - [ ] `get_user_activity(bot_id, period)` - активность

- [ ] Оптимизировать SQL запросы:
  - [ ] Использовать агрегацию
  - [ ] Добавить индексы
  - [ ] Использовать материализованные представления (опционально)

**Результат**: API аналитики возвращает данные

---

### Блок 5.2: Frontend аналитики (1 день)

- [ ] Установить recharts: `npm install recharts`
- [ ] `components/analytics/DashboardChart.jsx`:

  - [ ] LineChart для запросов по времени
  - [ ] BarChart для распределения по категориям

- [ ] `components/analytics/UsageStats.jsx`:

  - [ ] Card компоненты со статистикой
  - [ ] Icons для метрик

- [ ] `components/analytics/TopQueries.jsx`:

  - [ ] Table с топ запросами
  - [ ] Badge для частоты

- [ ] `components/analytics/DocumentUsage.jsx`:

  - [ ] Table с топ документами
  - [ ] Progress bar для usage_count

- [ ] Интегрировать в `DashboardPage.jsx` и `AnalyticsPage.jsx`

**Результат**: Графики и статистика отображаются

---

### Блок 5.3: Расширенная аналитика (1 день)

- [ ] Добавить фильтры по периодам:

  - [ ] DateRangePicker компонент
  - [ ] Presets: сегодня, неделя, месяц, custom

- [ ] Экспорт аналитики:

  - [ ] Кнопка "Export to CSV"
  - [ ] Генерация CSV файла
  - [ ] Скачивание файла

- [ ] Дополнительные графики:

  - [ ] Heatmap активности по часам/дням
  - [ ] Funnel для процесса бронирования
  - [ ] Pie chart для распределения по категориям

- [ ] Real-time обновление (опционально):
  - [ ] WebSocket или polling каждые 30 секунд
  - [ ] Автоматическое обновление графиков

**Результат**: Продвинутая аналитика готова

---

## ✅ ЭТАП 6: ТЕСТИРОВАНИЕ И ДОКУМЕНТАЦИЯ (2-3 дня)

### Блок 6.1: Backend тесты (1 день)

- [ ] Настроить pytest: `pip install pytest pytest-asyncio`
- [ ] `tests/conftest.py`:

  - [ ] Фикстура test database
  - [ ] Фикстура test client
  - [ ] Фикстура authenticated user

- [ ] Написать тесты:

  - [ ] `test_auth.py` - регистрация, вход, refresh token
  - [ ] `test_bots.py` - CRUD ботов
  - [ ] `test_prompts.py` - CRUD промптов, версионирование
  - [ ] `test_documents.py` - CRUD документов, синхронизация
  - [ ] `test_analytics.py` - получение статистики

- [ ] Запустить тесты: `pytest`
- [ ] Исправить failing тесты

**Результат**: Backend покрыт тестами

---

### Блок 6.2: Frontend тесты (опционально, 1 день)

- [ ] Настроить Vitest: `npm install -D vitest @testing-library/react`
- [ ] Написать тесты:

  - [ ] `BotForm.test.jsx` - тестирование формы
  - [ ] `DocumentTable.test.jsx` - тестирование таблицы
  - [ ] `LoginPage.test.jsx` - тестирование входа
  - [ ] `authStore.test.js` - тестирование store

- [ ] Запустить тесты: `npm run test`

**Результат**: Frontend покрыт тестами

---

### Блок 6.3: Интеграционные тесты (1 день)

Протестировать полный цикл:

- [ ] Создать бота через админку
- [ ] Создать коллекцию
- [ ] Добавить документы
- [ ] Проверить синхронизацию с Qdrant
- [ ] Создать промпт
- [ ] Активировать промпт
- [ ] Запустить Telegram бота
- [ ] Отправить сообщение боту
- [ ] Проверить что аналитика записалась
- [ ] Обновить промпт
- [ ] Проверить что бот получил обновление без перезапуска
- [ ] Просмотреть аналитику в админке

**Результат**: Весь flow работает end-to-end

---

### Блок 6.4: Документация (1 день)

- [ ] `docs/API.md`:

  - [ ] Описание всех API эндпоинтов
  - [ ] Примеры запросов/ответов
  - [ ] Коды ошибок

- [ ] `docs/DATABASE.md`:

  - [ ] ERD схема
  - [ ] Описание таблиц
  - [ ] Примеры SQL запросов

- [ ] `docs/DEPLOYMENT.md`:

  - [ ] Docker Compose для локальной разработки
  - [ ] Production деплой на VPS
  - [ ] Настройка CI/CD

- [ ] `docs/USAGE.md`:

  - [ ] Инструкция по работе с админкой
  - [ ] Как создать бота
  - [ ] Как добавить документы
  - [ ] Как обновить промпты

- [ ] Обновить основной `README.md`:
  - [ ] Описание проекта
  - [ ] Quick start
  - [ ] Скриншоты
  - [ ] Технологический стек

**Результат**: Полная документация готова

---

### Блок 6.5: Финальная проверка (0.5 дня)

- [ ] Code review всего кода
- [ ] Проверка безопасности:

  - [ ] SQL injection защита
  - [ ] XSS защита
  - [ ] CSRF защита
  - [ ] Rate limiting

- [ ] Оптимизация производительности:

  - [ ] Индексы в БД
  - [ ] Кеширование
  - [ ] Lazy loading в frontend

- [ ] Исправление всех TODO комментариев
- [ ] Проверка всех чекбоксов в этом плане

**Результат**: Проект готов к production

---

## 📈 Трекинг прогресса

Используйте чекбоксы для отслеживания прогресса:

- [ ] Задача не начата
- [x] Задача выполнена

**Текущий прогресс**: 0/150+ задач

---

**Дата создания**: 2024-12-15
**Версия**: 1.0
