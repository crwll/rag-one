"""
Конфигурация приложения
Загружает переменные окружения из .env файла
"""
import os
from dataclasses import dataclass
from dotenv import load_dotenv

# Загружаем переменные окружения из .env файла
load_dotenv()


@dataclass
class Config:
    """Класс конфигурации с настройками приложения"""

    # Telegram настройки
    TELEGRAM_BOT_TOKEN: str = os.getenv("TELEGRAM_BOT_TOKEN")

    # OpenAI настройки
    OPENAI_API_KEY: str = os.getenv("OPENAI_API_KEY")
    OPENAI_MODEL: str = "gpt-4o-mini"  # Дешевле для теста
    EMBEDDING_MODEL: str = "text-embedding-3-small"

    # Qdrant настройки
    QDRANT_URL: str = os.getenv("QDRANT_URL", "http://localhost:6333")
    QDRANT_COLLECTION: str = "test_knowledge"

    # RAG параметры
    TOP_K: int = 3  # Количество документов для контекста
    TEMPERATURE: float = 0.7

    def validate(self):
        """Проверка наличия обязательных переменных окружения"""
        errors = []

        if not self.TELEGRAM_BOT_TOKEN:
            errors.append("TELEGRAM_BOT_TOKEN не установлен в .env")

        if not self.OPENAI_API_KEY:
            errors.append("OPENAI_API_KEY не установлен в .env")

        if errors:
            raise ValueError(
                "Ошибка конфигурации:\n" + "\n".join(f"  - {e}" for e in errors)
            )


# Создаем единый экземпляр конфигурации
config = Config()
