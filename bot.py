"""
Telegram RAG Bot - Главный файл

Бот для взаимодействия с пользователями через Telegram.
Использует RAG (Retrieval Augmented Generation) для ответов на вопросы
и Tool Calling для создания бронирований.

Использование:
    python bot.py

Перед запуском:
1. Запустите Qdrant: docker run -d -p 6333:6333 qdrant/qdrant
2. Загрузите данные: python load_data.py
3. Настройте .env файл (TELEGRAM_BOT_TOKEN, OPENAI_API_KEY)
"""

import asyncio
import logging
import sys
from aiogram import Bot, Dispatcher, Router, F
from aiogram.types import Message, BotCommand
from aiogram.filters import Command
from aiogram.enums import ParseMode
from aiogram.client.default import DefaultBotProperties
from config import config
from rag_service import RAGService

# =============================================================================
# НАСТРОЙКА ЛОГИРОВАНИЯ
# =============================================================================

logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    handlers=[
        logging.StreamHandler(sys.stdout),
        logging.FileHandler('bot.log', encoding='utf-8')
    ]
)
logger = logging.getLogger(__name__)

# =============================================================================
# ИНИЦИАЛИЗАЦИЯ БОТА
# =============================================================================

# Проверка конфигурации
try:
    config.validate()
except ValueError as e:
    logger.error(f"Ошибка конфигурации: {e}")
    print(f"\n❌ {e}\n")
    print("Создайте файл .env на основе .env.example и заполните его!")
    sys.exit(1)

# Создаём бота и диспетчер
bot = Bot(
    token=config.TELEGRAM_BOT_TOKEN,
    default=DefaultBotProperties(parse_mode=ParseMode.HTML)
)
dp = Dispatcher()
router = Router()

# Создаём экземпляр RAG сервиса
rag_service = RAGService()

# =============================================================================
# КОМАНДЫ БОТА
# =============================================================================

@router.message(Command("start"))
async def cmd_start(message: Message):
    """
    Обработка команды /start
    Отправляет приветственное сообщение
    """
    user_id = message.from_user.id
    username = message.from_user.first_name or "друг"

    logger.info(f"Пользователь {user_id} (@{message.from_user.username}) запустил бота")

    welcome_text = f"""👋 Привет, {username}!

Я - умный ассистент салона красоты "Элегант".

<b>Что я умею:</b>
💇‍♀️ Отвечать на вопросы об услугах и ценах
📅 Рассказывать о режиме работы
💰 Информировать об акциях и скидках
📝 Помогать с бронированием услуг

<b>Примеры вопросов:</b>
• Сколько стоит стрижка?
• Какой у вас режим работы?
• Какие акции действуют?
• Хочу записаться на маникюр завтра в 15:00

Просто напишите ваш вопрос или скажите что хотите записаться! 😊

<i>Используйте /help для справки</i>"""

    await message.answer(welcome_text)


@router.message(Command("help"))
async def cmd_help(message: Message):
    """
    Обработка команды /help
    Показывает справку по командам и использованию
    """
    user_id = message.from_user.id
    logger.info(f"Пользователь {user_id} запросил справку")

    help_text = """❓ <b>СПРАВКА ПО ИСПОЛЬЗОВАНИЮ</b>

<b>Доступные команды:</b>
/start - Начать работу с ботом
/help - Показать эту справку
/clear - Очистить историю диалога
/stats - Показать статистику диалога

━━━━━━━━━━━━━━━━━━━━━━━━━━

<b>Как задавать вопросы:</b>
Просто напишите вопрос своими словами, например:
• Сколько стоит окрашивание?
• Когда вы работаете в субботу?
• Какие мастера у вас работают?

<b>Как записаться:</b>
Напишите что хотите записаться и укажите:
• Услугу (стрижка, маникюр, окрашивание и т.д.)
• Дату (завтра, послезавтра, 15 декабря и т.д.)
• Время (например: 15:00)
• Ваше имя
• Ваш телефон (+79001234567)

<i>Пример:</i>
"Хочу записаться на маникюр завтра в 15:00, меня зовут Анна, телефон +79001234567"

Бот сам уточнит недостающие данные, если что-то забыли!

━━━━━━━━━━━━━━━━━━━━━━━━━━

💡 <b>Советы:</b>
• Бот запоминает контекст диалога
• Используйте /clear если диалог запутался
• Пишите естественным языком
• Бот работает на технологии GPT-4"""

    await message.answer(help_text)


@router.message(Command("clear"))
async def cmd_clear(message: Message):
    """
    Обработка команды /clear
    Очищает историю диалога пользователя
    """
    user_id = message.from_user.id

    # Получаем длину истории до очистки
    history_length = rag_service.get_history_length(user_id)

    # Очищаем историю
    rag_service.clear_history(user_id)

    logger.info(f"История пользователя {user_id} очищена ({history_length} сообщений)")

    await message.answer(
        f"✅ История диалога очищена!\n\n"
        f"Удалено сообщений: {history_length}\n"
        f"Можете начать новый диалог."
    )


@router.message(Command("stats"))
async def cmd_stats(message: Message):
    """
    Обработка команды /stats
    Показывает статистику диалога пользователя
    """
    user_id = message.from_user.id
    history_length = rag_service.get_history_length(user_id)

    logger.info(f"Пользователь {user_id} запросил статистику")

    stats_text = f"""📊 <b>СТАТИСТИКА ВАШЕГО ДИАЛОГА</b>

👤 User ID: <code>{user_id}</code>
💬 Сообщений в истории: {history_length}
🤖 Модель: {config.OPENAI_MODEL}
🔍 Поиск документов: Top-{config.TOP_K}

━━━━━━━━━━━━━━━━━━━━━━━━━━

💡 <i>История диалога помогает боту понимать контекст.
Используйте /clear для очистки если нужно начать заново.</i>"""

    await message.answer(stats_text)


@router.message(F.text)
async def handle_message(message: Message):
    """
    Обработка текстовых сообщений от пользователей

    Основная логика:
    1. Показываем индикатор "печатает..."
    2. Отправляем сообщение в RAG сервис
    3. Получаем ответ и отправляем пользователю
    4. Обрабатываем ошибки
    """

    user_id = message.from_user.id
    username = message.from_user.username or "unknown"
    user_message = message.text

    # Логируем входящее сообщение
    logger.info(f"Сообщение от {user_id} (@{username}): {user_message[:100]}...")

    # Показываем что бот печатает
    await message.bot.send_chat_action(message.chat.id, "typing")

    try:
        # Обрабатываем через RAG сервис
        response = await rag_service.process_message(user_id, user_message)

        # Отправляем ответ
        await message.answer(response)

        logger.info(f"Ответ отправлен пользователю {user_id}")

    except Exception as e:
        logger.error(f"Ошибка обработки сообщения от {user_id}: {e}", exc_info=True)

        error_message = (
            "😔 Произошла ошибка при обработке вашего запроса.\n\n"
            "<b>Возможные причины:</b>\n"
            "• Сервис временно недоступен\n"
            "• Проблемы с подключением к базе знаний\n"
            "• Превышен лимит запросов\n\n"
            "<b>Что попробовать:</b>\n"
            "• Переформулируйте вопрос\n"
            "• Используйте /clear для очистки истории\n"
            "• Попробуйте через несколько минут\n\n"
            "Если проблема повторяется - свяжитесь с администратором."
        )

        await message.answer(error_message)


# =============================================================================
# ОБРАБОТКА ДРУГИХ ТИПОВ СООБЩЕНИЙ
# =============================================================================

@router.message(F.photo | F.video | F.document | F.voice | F.sticker)
async def handle_media(message: Message):
    """
    Обработка медиа-сообщений (фото, видео, документы и т.д.)
    Пока не поддерживается
    """
    user_id = message.from_user.id
    logger.info(f"Пользователь {user_id} отправил медиа (не поддерживается)")

    await message.answer(
        "📷 Извините, я пока не умею обрабатывать медиа-файлы.\n\n"
        "Пожалуйста, отправьте ваш вопрос текстом! 😊"
    )


# =============================================================================
# ИНИЦИАЛИЗАЦИЯ И ЗАПУСК
# =============================================================================

async def set_bot_commands(bot: Bot):
    """
    Установка меню команд бота

    Args:
        bot: Экземпляр бота
    """
    commands = [
        BotCommand(command="start", description="🏠 Начать работу"),
        BotCommand(command="help", description="❓ Справка"),
        BotCommand(command="clear", description="🧹 Очистить историю"),
        BotCommand(command="stats", description="📊 Статистика"),
    ]

    await bot.set_my_commands(commands)
    logger.info("Команды бота установлены")


async def on_startup():
    """Действия при запуске бота"""
    logger.info("="*70)
    logger.info("🤖 ЗАПУСК TELEGRAM RAG БОТА")
    logger.info("="*70)
    logger.info(f"Bot ID: {(await bot.get_me()).id}")
    logger.info(f"Bot Username: @{(await bot.get_me()).username}")
    logger.info(f"OpenAI Model: {config.OPENAI_MODEL}")
    logger.info(f"Qdrant URL: {config.QDRANT_URL}")
    logger.info(f"Qdrant Collection: {config.QDRANT_COLLECTION}")
    logger.info("="*70)

    # Устанавливаем команды
    await set_bot_commands(bot)

    print("\n" + "="*70)
    print("✅ БОТ УСПЕШНО ЗАПУЩЕН")
    print("="*70)
    print(f"Username: @{(await bot.get_me()).username}")
    print(f"Для остановки нажмите Ctrl+C")
    print("="*70 + "\n")


async def on_shutdown():
    """Действия при остановке бота"""
    logger.info("Бот останавливается...")
    await bot.session.close()
    logger.info("Бот остановлен")


async def main():
    """Главная функция для запуска бота"""

    # Подключаем роутер
    dp.include_router(router)

    # Регистрируем startup
    dp.startup.register(on_startup)
    dp.shutdown.register(on_shutdown)

    # Запускаем polling
    try:
        await dp.start_polling(bot, allowed_updates=dp.resolve_used_update_types())
    except Exception as e:
        logger.error(f"Критическая ошибка: {e}", exc_info=True)
        raise


# =============================================================================
# ТОЧКА ВХОДА
# =============================================================================

if __name__ == "__main__":
    try:
        asyncio.run(main())
    except KeyboardInterrupt:
        print("\n" + "="*70)
        print("👋 БОТ ОСТАНОВЛЕН ПОЛЬЗОВАТЕЛЕМ")
        print("="*70 + "\n")
        logger.info("Бот остановлен пользователем (Ctrl+C)")
    except Exception as e:
        print(f"\n❌ Критическая ошибка: {e}\n")
        logger.critical(f"Критическая ошибка при запуске: {e}", exc_info=True)
        sys.exit(1)
