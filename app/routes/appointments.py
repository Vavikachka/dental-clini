from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.ext.asyncio import AsyncSession
from app import crud, auth, schemas
from app.database import get_db

router = APIRouter(prefix="/appointments", tags=["appointments"])


@router.post("/{schedule_id}")
async def create_appointment(
    schedule_id: int,
    current_user=Depends(auth.get_current_user),
    db: AsyncSession = Depends(get_db)
):
    """Запись на прием (с защитой от двойной записи)"""
    appointment = await crud.create_appointment(db, current_user.id, schedule_id)
    return {"message": "Запись успешно создана", "appointment_id": appointment.id}


@router.delete("/{appointment_id}")
async def cancel_appointment(
    appointment_id: int,
    current_user=Depends(auth.get_current_user),
    db: AsyncSession = Depends(get_db)
):
    """Отмена записи"""
    result = await crud.cancel_appointment(db, appointment_id, current_user.id)
    return result


@router.get("/my")
async def get_my_appointments(
    current_user=Depends(auth.get_current_user),
    db: AsyncSession = Depends(get_db)
):
    """Просмотр своих записей"""
    appointments = await crud.get_user_appointments(db, current_user.id)
    return appointments


@router.get("/free-slots")
async def get_free_slots(db: AsyncSession = Depends(get_db)):
    """Просмотр всех свободных слотов"""
    slots = await crud.get_free_slots(db)
    return slots