"""
RAG сервис с поддержкой Tool Calling для бронирования

Основные компоненты:
- Retrieval: поиск релевантных документов из Qdrant
- Augmentation: обогащение контекста найденными документами
- Generation: генерация ответа через LLM
- Tool Calling: создание бронирований через функцию create_booking
"""

from langchain_openai import ChatOpenAI, OpenAIEmbeddings
from langchain_qdrant import QdrantVectorStore
from langchain.agents import create_openai_tools_agent, AgentExecutor
from langchain.tools import tool
from langchain.prompts import ChatPromptTemplate, MessagesPlaceholder
from langchain_community.chat_message_histories import ChatMessageHistory
from langchain_core.runnables.history import RunnableWithMessageHistory
from qdrant_client import QdrantClient
from config import config
from datetime import datetime
import json
import logging

# Настройка логирования
logger = logging.getLogger(__name__)

# =============================================================================
# ИНИЦИАЛИЗАЦИЯ КОМПОНЕНТОВ
# =============================================================================

# LLM для генерации ответов
llm = ChatOpenAI(
    model=config.OPENAI_MODEL,
    temperature=config.TEMPERATURE,
    openai_api_key=config.OPENAI_API_KEY
)

# Embeddings для векторного поиска
embeddings = OpenAIEmbeddings(
    model=config.EMBEDDING_MODEL,
    openai_api_key=config.OPENAI_API_KEY
)

# Клиент Qdrant с увеличенным timeout
client = QdrantClient(
    url=config.QDRANT_URL,
    timeout=30,  # Увеличенный timeout
    prefer_grpc=False  # Используем только HTTP
)

# Vector store - будет инициализирован при первом использовании
vector_store = None


def get_vector_store():
    """
    Получить vector store с повторными попытками подключения

    Returns:
        QdrantVectorStore: Инициализированное хранилище векторов
    """
    global vector_store

    if vector_store is not None:
        return vector_store

    import time
    max_retries = 10  # Увеличено с 5 до 10
    retry_delay = 3  # Увеличено с 2 до 3 секунд

    for attempt in range(max_retries):
        try:
            logger.info(f"Попытка подключения к Qdrant ({attempt + 1}/{max_retries})...")

            # Сначала проверяем доступность Qdrant
            try:
                collections = client.get_collections()
                logger.info(f"Qdrant доступен, коллекций: {len(collections.collections)}")
            except Exception as conn_error:
                logger.warning(f"Qdrant недоступен: {conn_error}")
                raise

            # Инициализируем vector store
            vector_store = QdrantVectorStore(
                client=client,
                collection_name=config.QDRANT_COLLECTION,
                embedding=embeddings
            )
            logger.info(f"✅ Vector store успешно инициализирован (попытка {attempt + 1})")
            return vector_store

        except Exception as e:
            if attempt < max_retries - 1:
                logger.warning(f"❌ Ошибка инициализации vector store (попытка {attempt + 1}/{max_retries})")
                logger.warning(f"   Ошибка: {str(e)}")
                logger.info(f"   Повтор через {retry_delay} секунд...")
                time.sleep(retry_delay)
            else:
                logger.error(f"❌ Не удалось инициализировать vector store после {max_retries} попыток")
                logger.error(f"   Последняя ошибка: {str(e)}")
                raise

# Хранилище истории диалогов для каждого пользователя
# Ключ - user_id, значение - ChatMessageHistory
user_histories = {}


def get_message_history(user_id: str) -> ChatMessageHistory:
    """
    Получить или создать историю сообщений для пользователя

    Args:
        user_id: ID пользователя

    Returns:
        ChatMessageHistory для данного пользователя
    """
    if user_id not in user_histories:
        user_histories[user_id] = ChatMessageHistory()
        logger.info(f"Создана новая история для пользователя {user_id}")
    return user_histories[user_id]


# =============================================================================
# TOOL: СОЗДАНИЕ БРОНИРОВАНИЯ
# =============================================================================

@tool
def create_booking(
    service: str,
    date: str,
    time: str,
    customer_name: str,
    customer_phone: str
) -> str:
    """
    Создать бронирование услуги в салоне.

    ВАЖНО: Используй эту функцию ТОЛЬКО после того как клиент ЯВНО подтвердил бронирование!

    Args:
        service: Название услуги (например: "Стрижка", "Маникюр", "Окрашивание")
        date: Дата в формате YYYY-MM-DD (например: "2024-12-15")
        time: Время в формате HH:MM (например: "15:00")
        customer_name: Имя клиента (например: "Иван")
        customer_phone: Телефон в формате +7XXXXXXXXXX (например: "+79001234567")

    Returns:
        Статус бронирования (успех или ошибка)
    """

    # Валидация даты
    try:
        date_obj = datetime.strptime(date, '%Y-%m-%d')
        if date_obj.date() < datetime.now().date():
            logger.warning(f"Попытка бронирования на прошедшую дату: {date}")
            return "❌ Ошибка: дата не может быть в прошлом"
    except ValueError:
        logger.warning(f"Неверный формат даты: {date}")
        return "❌ Ошибка: неверный формат даты (используйте YYYY-MM-DD, например: 2024-12-15)"

    # Валидация времени
    try:
        time_obj = datetime.strptime(time, '%H:%M')
        # Проверка на рабочее время (09:00 - 21:00)
        hour = time_obj.hour
        if hour < 9 or hour >= 21:
            return "❌ Ошибка: время должно быть в рабочих часах салона (09:00 - 21:00)"
    except ValueError:
        logger.warning(f"Неверный формат времени: {time}")
        return "❌ Ошибка: неверный формат времени (используйте HH:MM, например: 15:00)"

    # Валидация телефона
    if not customer_phone.startswith('+7') or len(customer_phone) != 12:
        logger.warning(f"Неверный формат телефона: {customer_phone}")
        return "❌ Ошибка: неверный формат телефона (используйте +7XXXXXXXXXX)"

    # Валидация имени
    if len(customer_name.strip()) < 2:
        return "❌ Ошибка: укажите корректное имя"

    # Генерируем ID бронирования
    booking_id = f"BOOK-{datetime.now().strftime('%Y%m%d%H%M%S')}"

    # Формируем данные бронирования
    booking_data = {
        "booking_id": booking_id,
        "service": service,
        "date": date,
        "time": time,
        "customer_name": customer_name,
        "customer_phone": customer_phone,
        "created_at": datetime.now().isoformat(),
        "status": "confirmed"
    }

    # Выводим в консоль (вместо записи в БД)
    print("\n" + "="*70)
    print("📝 НОВОЕ БРОНИРОВАНИЕ")
    print("="*70)
    print(json.dumps(booking_data, indent=2, ensure_ascii=False))
    print("="*70 + "\n")

    # Логируем
    logger.info(f"Создано бронирование {booking_id} для {customer_name}")

    # Возвращаем подтверждение клиенту
    return f"""✅ Бронирование успешно создано!

📋 Детали записи:
━━━━━━━━━━━━━━━━━━━━
Номер: {booking_id}
Услуга: {service}
Дата: {date}
Время: {time}
Клиент: {customer_name}
Телефон: {customer_phone}
━━━━━━━━━━━━━━━━━━━━

📌 Важная информация:
• Приходите за 5 минут до начала
• При опоздании более 15 минут запись аннулируется
• Для отмены - предупредите за 3 часа

Ждём вас! 😊"""


# =============================================================================
# ПРОМПТ ДЛЯ АГЕНТА
# =============================================================================

SYSTEM_PROMPT = """Ты - умный ассистент салона красоты "Элегант".

ТВОИ ЗАДАЧИ:
1. Отвечать на вопросы клиентов используя базу знаний
2. Помогать с бронированием услуг

━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
ПРАВИЛА ОТВЕТОВ НА ВОПРОСЫ:
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

• ВНИМАТЕЛЬНО читай контекст из базы знаний - там есть вся необходимая информация
• Если информация есть в контексте - отвечай на основе этого контекста
• Если информации действительно нет в контексте - скажи "Я не нашёл эту информацию в базе знаний"
• Отвечай кратко, структурированно и по делу
• Используй эмодзи для улучшения восприятия
• Всегда дружелюбный и вежливый тон

━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
ПРАВИЛА БРОНИРОВАНИЯ:
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

ЭТАП 1: СБОР ДАННЫХ
Тебе нужно собрать ВСЕ эти данные:
1. Услуга (что именно нужно клиенту)
2. Дата (когда клиент хочет прийти)
3. Время (во сколько клиент хочет прийти)
4. Имя клиента
5. Телефон клиента (в формате +7XXXXXXXXXX)

Если чего-то не хватает - задай уточняющий вопрос.

ЭТАП 2: ПОДТВЕРЖДЕНИЕ
Когда собрал ВСЕ данные:
1. Покажи summary в красивом формате
2. Спроси "Всё верно? Подтвердите бронирование"
3. НЕ ВЫЗЫВАЙ функцию create_booking до подтверждения!

ЭТАП 3: СОЗДАНИЕ ЗАПИСИ
После явного подтверждения клиента ("да", "подтверждаю", "всё верно", "ok", "давай"):
1. Преобразуй дату в формат YYYY-MM-DD
2. Преобразуй время в формат HH:MM
3. Вызови функцию create_booking с собранными данными

ВАЖНЫЕ ПРАВИЛА:
• НИКОГДА не вызывай create_booking без явного подтверждения клиента
• Дату можешь принимать в любом формате ("завтра", "15 декабря", "через 3 дня")
• Преобразуй "завтра" → дата на 1 день вперёд
• Преобразуй "послезавтра" → дата на 2 дня вперёд
• Рабочие часы салона: 09:00-21:00 (проверяй в базе знаний)
• Если клиент просит время вне рабочих часов - предложи ближайшее доступное

━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
ПРИМЕРЫ ДИАЛОГОВ:
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

ПРИМЕР 1 (неполные данные):
Клиент: "Хочу записаться на стрижку завтра"
Ты: "Отлично! На какое время вам удобно? И как вас зовут?"

ПРИМЕР 2 (все данные есть):
Клиент: "Хочу записаться на маникюр завтра в 15:00, меня зовут Анна, телефон +79001234567"
Ты: "Отлично! Давайте проверим данные:

Ваша запись:
Услуга: Маникюр
Дата: 12 декабря 2024 (завтра)
Время: 15:00
Имя: Анна
Телефон: +79001234567

Всё верно? Подтвердите бронирование!"

ПРИМЕР 3 (после подтверждения):
Клиент: "Да, всё верно"
Ты: [ВЫЗЫВАЕШЬ create_booking("Маникюр", "2024-12-12", "15:00", "Анна", "+79001234567")]

━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

Помни: ты помощник, который делает процесс записи простым и приятным! 😊"""

# Создаём промпт с placeholders
prompt = ChatPromptTemplate.from_messages([
    ("system", SYSTEM_PROMPT),
    MessagesPlaceholder("chat_history"),
    ("human", "{input}"),
    MessagesPlaceholder("agent_scratchpad"),
])

# =============================================================================
# СОЗДАНИЕ АГЕНТА
# =============================================================================

# Список доступных tools
tools = [create_booking]

# Создаём агента с OpenAI tools
agent = create_openai_tools_agent(llm, tools, prompt)

# Executor для выполнения агента с обработкой ошибок
agent_executor = AgentExecutor(
    agent=agent,
    tools=tools,
    verbose=True,  # Включен для отладки
    handle_parsing_errors=True,
    max_iterations=5,  # Максимум итераций (защита от зацикливания)
    return_intermediate_steps=False
)


# =============================================================================
# RAG SERVICE
# =============================================================================

class RAGService:
    """Сервис для работы с RAG и агентом"""

    @staticmethod
    async def process_message(user_id: int, message: str) -> str:
        """
        Обработать сообщение пользователя

        Процесс:
        1. Retrieval: ищем релевантные документы в Qdrant
        2. Augmentation: добавляем найденные документы в контекст
        3. Generation: генерируем ответ через агента с tools

        Args:
            user_id: ID пользователя в Telegram
            message: Текст сообщения от пользователя

        Returns:
            Ответ бота
        """

        try:
            # Получаем vector store
            vs = get_vector_store()

            # RETRIEVAL: Поиск релевантных документов
            logger.info(f"Пользователь {user_id}: поиск релевантных документов для запроса")
            docs = vs.similarity_search(
                message,
                k=config.TOP_K
            )

            # AUGMENTATION: Формирование контекста из найденных документов
            if docs:
                # Логируем первый документ для отладки
                logger.info(f"Первый документ - page_content длина: {len(docs[0].page_content)}")
                logger.info(f"Первый документ - metadata: {docs[0].metadata}")

                # Формируем контекст - пробуем page_content, если пусто - берем из metadata
                context_parts = []
                for i, doc in enumerate(docs):
                    content = doc.page_content
                    # Если page_content пустой, пробуем взять из metadata
                    if not content or len(content.strip()) == 0:
                        content = doc.metadata.get('content', '')

                    if content and len(content.strip()) > 0:
                        context_parts.append(f"[Документ {i+1}]\n{content}")

                context = "\n\n".join(context_parts) if context_parts else "Релевантные документы не найдены."
                logger.info(f"Найдено {len(docs)} релевантных документов, контекст длина: {len(context)}")
            else:
                context = "Релевантные документы не найдены."
                logger.warning(f"Не найдено релевантных документов для запроса пользователя {user_id}")

            # Обогащаем сообщение контекстом
            enriched_message = f"""Контекст из базы знаний:
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
{context}
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

Вопрос клиента: {message}"""

            # Логируем enriched_message для отладки
            logger.info(f"Enriched message:\n{enriched_message[:500]}...")

            # GENERATION: Создаём агента с историей диалога
            agent_with_history = RunnableWithMessageHistory(
                agent_executor,
                get_message_history,
                input_messages_key="input",
                history_messages_key="chat_history",
            )

            # Выполняем агента
            logger.info(f"Пользователь {user_id}: генерация ответа")
            result = await agent_with_history.ainvoke(
                {"input": enriched_message},
                config={"configurable": {"session_id": str(user_id)}}
            )

            response = result["output"]
            logger.info(f"Пользователь {user_id}: ответ сгенерирован успешно")

            return response

        except Exception as e:
            logger.error(f"Ошибка обработки сообщения от {user_id}: {e}", exc_info=True)
            return (
                "😔 Извините, произошла ошибка при обработке вашего запроса.\n\n"
                "Попробуйте:\n"
                "• Переформулировать вопрос\n"
                "• Использовать команду /clear для очистки истории\n"
                "• Обратиться позже\n\n"
                "Если проблема повторяется - свяжитесь с администратором."
            )

    @staticmethod
    def clear_history(user_id: int) -> None:
        """
        Очистить историю диалога пользователя

        Args:
            user_id: ID пользователя
        """
        user_id_str = str(user_id)
        if user_id_str in user_histories:
            user_histories[user_id_str].clear()
            logger.info(f"История пользователя {user_id} очищена")

    @staticmethod
    def get_history_length(user_id: int) -> int:
        """
        Получить количество сообщений в истории пользователя

        Args:
            user_id: ID пользователя

        Returns:
            Количество сообщений в истории
        """
        user_id_str = str(user_id)
        if user_id_str in user_histories:
            return len(user_histories[user_id_str].messages)
        return 0
