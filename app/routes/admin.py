from fastapi import APIRouter, Depends, HTTPException, Request
from fastapi.templating import Jinja2Templates
from sqlalchemy.ext.asyncio import AsyncSession
from app import crud, auth, schemas
from app.database import get_db
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent
templates = Jinja2Templates(directory=str(BASE_DIR / "templates"))

router = APIRouter(prefix="/admin", tags=["admin"])


def check_admin(current_user):
    """Проверка прав администратора"""
    if current_user.role != "admin":
        raise HTTPException(status_code=403, detail="Доступ только для администратора")
    return current_user


@router.get("/dashboard")
async def admin_dashboard(
    request: Request,
    current_user=Depends(auth.get_current_user),
    db: AsyncSession = Depends(get_db)
):
    check_admin(current_user)
    doctors = await crud.get_all_doctors(db)
    return templates.TemplateResponse(
        "admin.html",
        {"request": request, "doctors": doctors}
    )


@router.post("/doctors")
async def create_doctor(
    doctor_data: schemas.DoctorCreate,
    current_user=Depends(auth.get_current_user),
    db: AsyncSession = Depends(get_db)
):
    check_admin(current_user)
    doctor = await crud.create_doctor(db, doctor_data)
    return doctor


@router.delete("/doctors/{doctor_id}")
async def delete_doctor(
    doctor_id: int,
    current_user=Depends(auth.get_current_user),
    db: AsyncSession = Depends(get_db)
):
    check_admin(current_user)
    success = await crud.delete_doctor(db, doctor_id)
    if not success:
        raise HTTPException(status_code=404, detail="Врач не найден")
    return {"message": "Врач удален"}


@router.post("/schedules")
async def create_schedule(
    schedule: schemas.ScheduleCreate,
    current_user=Depends(auth.get_current_user),
    db: AsyncSession = Depends(get_db)
):
    check_admin(current_user)
    new_slot = await crud.create_schedule(db, schedule.doctor_id, schedule.slot_time)
    return new_slot