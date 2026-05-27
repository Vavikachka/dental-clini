from fastapi import FastAPI, Depends, Request
from fastapi.templating import Jinja2Templates
from fastapi.staticfiles import StaticFiles
from sqlalchemy.ext.asyncio import AsyncSession
from pathlib import Path
from app.database import engine, Base, get_db
from app import crud
from app.routes import users, appointments, admin
from app.auth import get_current_user

# Создаем папку для статики (если нужна)
BASE_DIR = Path(__file__).resolve().parent
templates = Jinja2Templates(directory=str(BASE_DIR / "templates"))

app = FastAPI(title="Запись к стоматологу")


# Создание таблиц при старте (только для SQLite)
@app.on_event("startup")
async def init_db():
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)


# Подключаем роутеры
app.include_router(users.router)
app.include_router(appointments.router)
app.include_router(admin.router)


# Главная страница (список врачей)
@app.get("/")
async def home(request: Request, db: AsyncSession = Depends(get_db)):
    doctors = await crud.get_all_doctors(db)
    return templates.TemplateResponse("index.html", {"request": request, "doctors": doctors})


# Страница логина
@app.get("/login")
async def login_page(request: Request):
    return templates.TemplateResponse("login.html", {"request": request})


# Страница регистрации
@app.get("/register")
async def register_page(request: Request):
    return templates.TemplateResponse("register.html", {"request": request})


# Дашборд пациента (личный кабинет)
@app.get("/dashboard")
async def dashboard_page(
    request: Request,
    current_user=Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    appointments = await crud.get_user_appointments(db, current_user.id)
    free_slots = await crud.get_free_slots(db)
    return templates.TemplateResponse(
        "dashboard.html",
        {"request": request, "appointments": appointments, "free_slots": free_slots, "user": current_user}
    )