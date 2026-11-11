from collections.abc import Sequence
from datetime import date

from sqlalchemy import select, update
from sqlalchemy.ext.asyncio import AsyncSession

from .models import Client as ClientModel
from .models import EmploymentType as EmploymentTypeModel
from .models import History as HistoryModel
from .schema import EmploymentType as EmploymentTypeEnum
from .schema import History as HistorySchema
from .schema import HistoryCreate as HistoryCreateSchema
from .schema import PhoneNumber as PhoneNumberSchema
from .schema import ProductStatuses
from .schema import UserData as UserDataSchema
from .schema import UserDataCreate as UserDataCreateSchema


async def get_employment_type_id(db: AsyncSession, employment_type: str) -> int | None:
    select_q = select(EmploymentTypeModel).filter(
        EmploymentTypeModel.employment_type == employment_type
    )
    employment = (await db.execute(select_q)).first()

    if employment is None:
        return None

    return employment[0].id  # type: ignore[no-any-return]


async def get_employment_type_by_id(db: AsyncSession, id: int) -> str | None:
    select_q = select(EmploymentTypeModel).filter(EmploymentTypeModel.id == id)
    employment = (await db.execute(select_q)).first()

    if employment is None:
        return None

    return employment[0].employment_type  # type: ignore[no-any-return]


async def get_client_data_by_number(
    db: AsyncSession, phone_number: PhoneNumberSchema
) -> UserDataSchema | None:
    q = select(ClientModel).filter(ClientModel.phone == int(phone_number.phone_number))

    r = (await db.execute(q)).scalar()

    if r is None:
        return None

    employment_type = await get_employment_type_by_id(db, r.employment_type_id)
    if employment_type is None:
        raise KeyError(f"Тип занятости c id={r.employment_type_id} не найден")

    return UserDataSchema(
        age=r.age,
        monthly_income=r.monthly_income,
        employment_type=EmploymentTypeEnum(employment_type),
        has_property=r.has_property,
        phone=PhoneNumberSchema(phone_number=str(r.phone)),
        id=r.id,
    )


async def post_client(db: AsyncSession, client: UserDataCreateSchema) -> UserDataSchema:
    employment_type_id = await get_employment_type_id(db, client.employment_type.value)
    if employment_type_id is None:
        raise KeyError(f"Тип занятости {client.employment_type.value} не найден")

    client_model = ClientModel(
        phone=int(client.phone.phone_number),
        age=client.age,
        monthly_income=client.monthly_income,
        employment_type_id=employment_type_id,
        has_property=client.has_property,
    )

    db.add(client_model)
    await db.commit()
    await db.refresh(client_model)

    return UserDataSchema(
        age=client_model.age,
        monthly_income=client_model.monthly_income,
        employment_type=client.employment_type,
        has_property=client_model.has_property,
        phone=PhoneNumberSchema(phone_number=str(client_model.phone)),
        id=client_model.id,
    )


async def post_history(db: AsyncSession, history: HistoryCreateSchema) -> HistorySchema:
    history_model = HistoryModel(
        loan_id=history.loan_id,
        owner_id=history.owner_id,
        product_name=history.product_name,
        amount=history.amount,
        issue_date=history.issue_date,
        term_days=history.term_days,
        status=history.status.value,
        close_date=history.close_date,
    )

    db.add(history_model)
    await db.commit()
    await db.refresh(history_model)

    return HistorySchema(
        loan_id=history_model.loan_id,
        owner_id=history_model.owner_id,
        product_name=history_model.product_name,
        amount=history_model.amount,
        issue_date=history_model.issue_date,
        term_days=history_model.term_days,
        status=ProductStatuses(history_model.status),
        close_date=history_model.close_date,
    )


async def get_history_by_owner_id(
    db: AsyncSession, client_id: int
) -> Sequence[HistorySchema]:
    q = select(HistoryModel).filter(HistoryModel.owner_id == client_id)

    r = (await db.execute(q)).scalars().all()
    return [
        HistorySchema(
            loan_id=history_model.loan_id,
            owner_id=history_model.owner_id,
            product_name=history_model.product_name,
            amount=history_model.amount,
            issue_date=history_model.issue_date,
            term_days=history_model.term_days,
            status=ProductStatuses(history_model.status),
            close_date=history_model.close_date,
        )
        for history_model in r
    ]


async def get_history_by_id(db: AsyncSession, loan_id: str) -> HistorySchema | None:
    q = select(HistoryModel).filter(HistoryModel.loan_id == loan_id)

    r = (await db.execute(q)).scalar()

    if r is None:
        return None

    return HistorySchema(
        loan_id=r.loan_id,
        owner_id=r.owner_id,
        product_name=r.product_name,
        amount=r.amount,
        issue_date=r.issue_date,
        term_days=r.term_days,
        status=ProductStatuses(r.status),
        close_date=r.close_date,
    )


async def update_client(
    db: AsyncSession, client: UserDataSchema
) -> UserDataSchema | None:
    employment_type_id = await get_employment_type_id(db, client.employment_type.value)
    if employment_type_id is None:
        raise KeyError(f"Тип занятости {client.employment_type} не найден")

    update_q = (
        update(ClientModel)
        .where(ClientModel.id == client.id)
        .values(
            age=client.age,
            monthly_income=client.monthly_income,
            employment_type_id=employment_type_id,
            has_property=client.has_property,
        )
    )

    await db.execute(update_q)
    await db.commit()

    # Получение обновленной записи
    client_q = select(ClientModel).filter(ClientModel.id == client.id)
    r = (await db.execute(client_q)).scalar()

    if r is None:
        return None

    return UserDataSchema(
        age=r.age,
        monthly_income=r.monthly_income,
        employment_type=client.employment_type,
        has_property=r.has_property,
        phone=PhoneNumberSchema(phone_number=str(r.phone)),
        id=r.id,
    )


async def update_history_close(
    db: AsyncSession, loan_id: str, close_date: date
) -> HistorySchema | None:
    update_q = (
        update(HistoryModel)
        .where(HistoryModel.loan_id == loan_id)
        .values(close_date=close_date, status=False)
    )

    await db.execute(update_q)
    await db.commit()

    # Получение обновленной записи
    history_q = select(HistoryModel).filter(HistoryModel.loan_id == loan_id)
    r = (await db.execute(history_q)).scalar()

    if r is None:
        return None

    return HistorySchema(
        loan_id=r.loan_id,
        owner_id=r.owner_id,
        product_name=r.product_name,
        amount=r.amount,
        issue_date=r.issue_date,
        term_days=r.term_days,
        status=ProductStatuses(r.status),
        close_date=r.close_date,
    )
