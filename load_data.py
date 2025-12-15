"""
Скрипт для загрузки тестовых данных в Qdrant

Использование:
    python load_data.py

Перед запуском:
1. Убедитесь что Qdrant запущен (docker run -d -p 6333:6333 qdrant/qdrant)
2. Заполните test_data_template.py своими данными
3. Настройте .env файл с OPENAI_API_KEY
"""

from qdrant_client import QdrantClient
from qdrant_client.models import Distance, VectorParams
from langchain_openai import OpenAIEmbeddings
from langchain_qdrant import QdrantVectorStore
from langchain.schema import Document
from config import config
from test_data_template import TEST_DOCUMENTS
import sys


def check_qdrant_connection(client: QdrantClient) -> bool:
    """
    Проверка подключения к Qdrant

    Args:
        client: Клиент Qdrant

    Returns:
        True если подключение успешно, False иначе
    """
    try:
        client.get_collections()
        return True
    except Exception as e:
        print(f"❌ Ошибка подключения к Qdrant: {e}")
        print(f"\nПроверьте что:")
        print(f"  1. Qdrant запущен (docker ps | grep qdrant)")
        print(f"  2. URL правильный в .env: QDRANT_URL={config.QDRANT_URL}")
        print(f"\nЧтобы запустить Qdrant:")
        print(f"  docker run -d -p 6333:6333 -p 6334:6334 qdrant/qdrant")
        return False


def load_data_to_qdrant():
    """Загрузить тестовые данные в Qdrant"""

    print("="*70)
    print("🚀 ЗАГРУЗКА ДАННЫХ В QDRANT")
    print("="*70)

    # Валидация конфигурации
    try:
        config.validate()
    except ValueError as e:
        print(f"\n❌ {e}\n")
        print("Создайте файл .env на основе .env.example и заполните его!")
        sys.exit(1)

    # Проверка что есть данные для загрузки
    if not TEST_DOCUMENTS:
        print("\n❌ Нет данных для загрузки!")
        print("Откройте test_data_template.py и добавьте документы в список TEST_DOCUMENTS\n")
        sys.exit(1)

    print(f"\n📄 Найдено документов для загрузки: {len(TEST_DOCUMENTS)}")

    # Подключение к Qdrant
    print(f"🔌 Подключение к Qdrant ({config.QDRANT_URL})...")
    client = QdrantClient(url=config.QDRANT_URL)

    if not check_qdrant_connection(client):
        sys.exit(1)

    print("✅ Подключение к Qdrant успешно")

    # Инициализация embeddings
    print(f"🤖 Инициализация OpenAI Embeddings ({config.EMBEDDING_MODEL})...")
    try:
        embeddings = OpenAIEmbeddings(
            model=config.EMBEDDING_MODEL,
            openai_api_key=config.OPENAI_API_KEY
        )
    except Exception as e:
        print(f"❌ Ошибка инициализации OpenAI: {e}")
        print("Проверьте OPENAI_API_KEY в .env файле")
        sys.exit(1)

    # Создаём документы LangChain
    print(f"\n🔄 Подготовка документов...")
    print("-"*70)

    documents = []
    for i, doc in enumerate(TEST_DOCUMENTS, 1):
        try:
            # Показываем прогресс
            content_preview = doc["content"][:100].replace("\n", " ").strip()
            print(f"  [{i}/{len(TEST_DOCUMENTS)}] {content_preview}...")

            # Создаём документ LangChain
            langchain_doc = Document(
                page_content=doc["content"],
                metadata=doc["metadata"]
            )
            documents.append(langchain_doc)

        except Exception as e:
            print(f"    ❌ Ошибка обработки документа {i}: {e}")
            continue

    if not documents:
        print("\n❌ Не удалось создать ни одного документа!")
        sys.exit(1)

    # Загружаем документы через LangChain QdrantVectorStore
    print(f"\n📤 Загрузка {len(documents)} документов в Qdrant...")
    try:
        QdrantVectorStore.from_documents(
            documents=documents,
            embedding=embeddings,
            url=config.QDRANT_URL,
            collection_name=config.QDRANT_COLLECTION,
            force_recreate=True,  # Пересоздаем коллекцию
        )
        print(f"  ✅ Документы успешно загружены")
    except Exception as e:
        print(f"❌ Ошибка загрузки в Qdrant: {e}")
        import traceback
        traceback.print_exc()
        sys.exit(1)

    # Проверка загрузки
    print(f"\n🔍 Проверка загрузки...")
    try:
        info = client.get_collection(config.QDRANT_COLLECTION)
        print(f"  ✅ Векторов в коллекции: {info.vectors_count}")
    except Exception as e:
        print(f"  ⚠️  Не удалось получить информацию о коллекции: {e}")

    # Успешное завершение
    print("\n" + "="*70)
    print(f"✅ ДАННЫЕ УСПЕШНО ЗАГРУЖЕНЫ В QDRANT!")
    print("="*70)
    print(f"Коллекция: {config.QDRANT_COLLECTION}")
    print(f"Документов: {len(points)}")
    print(f"Модель embeddings: {config.EMBEDDING_MODEL}")
    print("\nТеперь можно запускать бота: python bot.py")
    print("="*70 + "\n")


if __name__ == "__main__":
    try:
        load_data_to_qdrant()
    except KeyboardInterrupt:
        print("\n\n⚠️  Загрузка прервана пользователем")
        sys.exit(1)
    except Exception as e:
        print(f"\n❌ Неожиданная ошибка: {e}")
        import traceback
        traceback.print_exc()
        sys.exit(1)
