from sqlalchemy.ext.asyncio import create_async_engine, AsyncSession, async_sessionmaker
from sqlalchemy.orm import declarative_base

# SQLite для разработки (асинхронный драйвер aiosqlite)
DATABASE_URL = "sqlite+aiosqlite:///./clinic.db"

# Создаем асинхронный движок
engine = create_async_engine(DATABASE_URL, echo=True)

# Фабрика сессий
AsyncSessionLocal = async_sessionmaker(
    engine, class_=AsyncSession, expire_on_commit=False
)

# Базовый класс для моделей
Base = declarative_base()


# Функция-зависимость для получения сессии БД
async def get_db():
    async with AsyncSessionLocal() as session:
        yield session