from datetime import date
from logging import getLogger

from sqlalchemy import select, update
from sqlalchemy.exc import IntegrityError
from sqlalchemy.ext.asyncio import AsyncSession

from src.app.api.user_data.domain.schema import EmploymentType, ProductStatuses
from src.app.api.user_data.domain.schema import History as HistorySchema
from src.app.api.user_data.domain.schema import HistoryCreate as HistoryCreateSchema
from src.app.api.user_data.domain.schema import PhoneNumber as PhoneNumberSchema
from src.app.api.user_data.domain.schema import UserData as UserDataSchema
from src.app.api.user_data.domain.schema import UserDataCreate as UserDataCreateSchema
from src.app.api.user_data.storage.models import History as HistoryModel
from src.app.api.user_data.storage.models import Profile as ProfileModel
from src.app.api.user_data.storage.repository.base_repository import (
    HistoryRepository,
    ProfileRepository,
)

logger = getLogger(__name__)


class SQLAlchemyProfileRepository(ProfileRepository):
    """
    Класс репозитория для клиентов, работающий с SQLAlchemy и PostgreSQL.
    """

    def __init__(self, db: AsyncSession):
        self.db = db

    async def get_profile_data_by_phone(self, phone: str) -> UserDataSchema | None:
        """
        Получение данных профиля клиента по номеру телефона.
        """
        query = select(ProfileModel).filter(ProfileModel.phone == phone)

        result = (await self.db.execute(query)).scalar()

        if result is None:
            return None

        return UserDataSchema(
            age=result.age,
            monthly_income=result.monthly_income,
            employment_type=EmploymentType(result.employment_type),
            has_property=result.has_property,
            phone=PhoneNumberSchema(root=result.phone),
            id=result.id,
        )

    async def post_profile(self, profile: UserDataCreateSchema) -> UserDataSchema:
        """
        Сохранение профиля клиента.
        """
        profile_model = ProfileModel(
            phone=profile.phone.root,
            age=profile.age,
            monthly_income=profile.monthly_income,
            employment_type=profile.employment_type.value,
            has_property=profile.has_property,
        )
        try:
            self.db.add(profile_model)
            await self.db.commit()
            await self.db.refresh(profile_model)
        except IntegrityError as err:
            await self.db.rollback()
            raise KeyError("Профиль с данным номером телефона уже существует.") from err

        return UserDataSchema(
            age=profile_model.age,
            monthly_income=profile_model.monthly_income,
            employment_type=profile.employment_type,
            has_property=profile_model.has_property,
            phone=PhoneNumberSchema(root=profile_model.phone),
            id=profile_model.id,
        )

    async def update_profile(self, profile: UserDataSchema) -> UserDataSchema | None:
        """
        Обновление данных профиля клиента по номеру телефона.
        """
        query = (
            update(ProfileModel)
            .where(ProfileModel.phone == profile.phone.root)
            .values(
                age=profile.age,
                monthly_income=profile.monthly_income,
                employment_type=profile.employment_type.value,
                has_property=profile.has_property,
            )
            .returning(ProfileModel)
        )

        result = (await self.db.execute(query)).scalar_one_or_none()
        await self.db.commit()

        if result is None:
            raise KeyError("Кредитная история для обновления не найдена.")

        return UserDataSchema(
            age=result.age,
            monthly_income=result.monthly_income,
            employment_type=EmploymentType(profile.employment_type),
            has_property=result.has_property,
            phone=PhoneNumberSchema(root=result.phone),
            id=result.id,
        )


class SQLAlchemyHistoryRepository(HistoryRepository):
    """
    Класс репозитория для кредитных историй, работающий с SQLalchemy и PostgreSQL.
    """

    def __init__(self, db: AsyncSession):
        self.db = db

    async def get_history_by_id(self, loan_id: str) -> HistorySchema | None:
        """
        Получение данных записи кредитной истории по id записи.
        """
        query = select(HistoryModel).filter(HistoryModel.loan_id == loan_id)

        result = (await self.db.execute(query)).scalar()

        if result is None:
            return None

        return HistorySchema(
            loan_id=result.loan_id,
            owner_id=result.owner_id,
            product_name=result.product_name,
            amount=result.amount,
            issue_date=result.issue_date,
            term_days=result.term_days,
            status=ProductStatuses(result.status),
            close_date=result.close_date,
        )

    async def get_history_by_owner_id(self, profile_id: int) -> list[HistorySchema]:
        """
        Получение всех записей кредитной истории клиента по id его профиля.
        """
        query = select(HistoryModel).filter(HistoryModel.owner_id == profile_id)

        result = (await self.db.execute(query)).scalars().all()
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
            for history_model in result
        ]

    async def post_history(self, history: HistoryCreateSchema) -> HistorySchema:
        """
        Сохранение записи кредитной истории.
        """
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
        try:
            self.db.add(history_model)
            await self.db.commit()
            await self.db.refresh(history_model)
        except IntegrityError as err:
            await self.db.rollback()
            raise KeyError("История с данным loan_id уже существует") from err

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

    async def update_history_set_status_to_closed(
        self, loan_id: str, close_date: date
    ) -> HistorySchema:
        """
        Обновление статуса кредитной истории на `closed` с указанием даты закрытия.

        Args:
            close_date (date): Дата закрытия кредита в формате "YYYY-MM-DD".
        """
        query = (
            update(HistoryModel)
            .where(HistoryModel.loan_id == loan_id)
            .values(close_date=close_date, status=ProductStatuses.CLOSED.value)
            .returning(HistoryModel)
        )

        result = (await self.db.execute(query)).scalar_one_or_none()
        await self.db.commit()

        if result is None:
            raise KeyError("Кредитная история для обновления не найдена.")

        return HistorySchema(
            loan_id=result.loan_id,
            owner_id=result.owner_id,
            product_name=result.product_name,
            amount=result.amount,
            issue_date=result.issue_date,
            term_days=result.term_days,
            status=ProductStatuses(result.status),
            close_date=result.close_date,
        )
