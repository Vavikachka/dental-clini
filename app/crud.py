from sqlalchemy import select, update
from sqlalchemy.ext.asyncio import AsyncSession
from app import models, schemas
from app.auth import get_password_hash
from fastapi import HTTPException


# ---- Пользователи ----
async def get_user_by_email(db: AsyncSession, email: str):
    result = await db.execute(select(models.User).where(models.User.email == email))
    return result.scalar_one_or_none()


async def get_user_by_id(db: AsyncSession, user_id: int):
    result = await db.execute(select(models.User).where(models.User.id == user_id))
    return result.scalar_one_or_none()


async def create_user(db: AsyncSession, user_data: schemas.UserCreate):
    hashed_password = get_password_hash(user_data.password)
    user = models.User(
        email=user_data.email,
        hashed_password=hashed_password,
        role="patient"  # по умолчанию пациент
    )
    db.add(user)
    await db.commit()
    await db.refresh(user)
    return user


# ---- Врачи ----
async def get_all_doctors(db: AsyncSession):
    result = await db.execute(select(models.Doctor))
    return result.scalars().all()


async def get_doctor_by_id(db: AsyncSession, doctor_id: int):
    result = await db.execute(select(models.Doctor).where(models.Doctor.id == doctor_id))
    return result.scalar_one_or_none()


async def create_doctor(db: AsyncSession, doctor_data: schemas.DoctorCreate):
    doctor = models.Doctor(name=doctor_data.name, specialty=doctor_data.specialty)
    db.add(doctor)
    await db.commit()
    await db.refresh(doctor)
    return doctor


async def delete_doctor(db: AsyncSession, doctor_id: int):
    doctor = await get_doctor_by_id(db, doctor_id)
    if doctor:
        await db.delete(doctor)
        await db.commit()
        return True
    return False


# ---- Расписание ----
async def get_free_slots(db: AsyncSession):
    """Получить все свободные слоты"""
    result = await db.execute(
        select(models.Schedule).where(models.Schedule.is_booked == False)
    )
    return result.scalars().all()


async def get_slot_by_id(db: AsyncSession, slot_id: int):
    result = await db.execute(select(models.Schedule).where(models.Schedule.id == slot_id))
    return result.scalar_one_or_none()


async def create_schedule(db: AsyncSession, doctor_id: int, slot_time):
    schedule = models.Schedule(doctor_id=doctor_id, slot_time=slot_time, is_booked=False)
    db.add(schedule)
    await db.commit()
    await db.refresh(schedule)
    return schedule


# ---- Записи ----
async def get_user_appointments(db: AsyncSession, user_id: int):
    result = await db.execute(
        select(models.Appointment).where(models.Appointment.user_id == user_id)
    )
    return result.scalars().all()


async def create_appointment(db: AsyncSession, user_id: int, schedule_id: int):
    """Транзакционная запись с защитой от двойного бронирования"""
    # Проверяем, что слот существует и не занят
    result = await db.execute(
        select(models.Schedule)
        .where(models.Schedule.id == schedule_id)
        .with_for_update()
    )
    slot = result.scalar_one_or_none()

    if not slot:
        raise HTTPException(status_code=404, detail="Слот не найден")

    if slot.is_booked:
        raise HTTPException(status_code=400, detail="Слот уже занят")

    # Бронируем слот
    slot.is_booked = True

    # Создаём запись
    appointment = models.Appointment(
        user_id=user_id,
        schedule_id=schedule_id
    )
    db.add(appointment)

    # Сохраняем изменения
    await db.commit()
    await db.refresh(appointment)

    return appointment



async def cancel_appointment(db: AsyncSession, appointment_id: int, user_id: int):
    """Отмена записи с освобождением слота"""
    async with db.begin():
        result = await db.execute(
            select(models.Appointment).where(models.Appointment.id == appointment_id)
        )
        appointment = result.scalar_one_or_none()

        if not appointment:
            raise HTTPException(status_code=404, detail="Запись не найдена")

        if appointment.user_id != user_id:
            raise HTTPException(status_code=403, detail="Нет прав для отмены этой записи")

        # Освобождаем слот
        slot = await get_slot_by_id(db, appointment.schedule_id)
        if slot:
            slot.is_booked = False

        await db.delete(appointment)

    return {"message": "Запись отменена"}