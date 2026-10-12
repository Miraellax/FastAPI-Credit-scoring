from collections.abc import Callable
from datetime import date
from typing import Annotated

from fastapi import APIRouter, Depends, HTTPException, Response, status
from pydantic import ValidationError

from .schema import GetUserDataResult, ProductStatuses, PutUserDataRequest
from .schema import History as HistorySchema
from .schema import HistoryEditable as HistoryEditableSchema
from .schema import PhoneNumber as PhoneNumberSchema
from .schema import UserData as UserDataSchema
from .schema import UserDataEditable as UserDataEditableSchema
from .service import (
    get_get_client_by_number,
    get_get_client_history,
    get_get_history_by_loan_id,
    get_post_history_data,
    get_post_profile_data,
    get_update_loan_close_date,
    get_update_profile_data_by_phone_number,
)

router = APIRouter(prefix="/api/user-data", tags=["User Data"])


@router.get("/", response_model=GetUserDataResult)
async def get_user_data(
    phone: str,
    get_client_by_number: Annotated[
        Callable[[PhoneNumberSchema], UserDataSchema | None],
        Depends(get_get_client_by_number),
    ],
    get_client_history: Annotated[
        Callable[[int], list[HistorySchema]], Depends(get_get_client_history)
    ],
) -> GetUserDataResult:
    # Проверка номера телефона
    try:
        phone_number = PhoneNumberSchema(phone_number=phone)
    except ValidationError as e:
        raise HTTPException(status_code=422, detail=e.errors()[0]["msg"]) from e

    # Получение данных профиля клиента
    client_data = get_client_by_number(phone_number)
    if client_data is None:
        raise HTTPException(
            status_code=404,
            detail="Клиент с указанным номером телефона не найден",
        )

    # Получение истории клиента
    client_history = get_client_history(client_data.id)

    result = GetUserDataResult(client=client_data, history=client_history)

    return result  # noqa: RET504


@router.put("/", response_model=None)
async def put_user_data(
    body: PutUserDataRequest,
    response: Response,
    get_client_by_number: Annotated[
        Callable[[PhoneNumberSchema], UserDataSchema | None],
        Depends(get_get_client_by_number),
    ],
    get_history_by_loan_id: Annotated[
        Callable[[str], HistorySchema | None], Depends(get_get_history_by_loan_id)
    ],
    post_profile_data: Annotated[
        Callable[[UserDataEditableSchema, PhoneNumberSchema], UserDataSchema],
        Depends(get_post_profile_data),
    ],
    post_history_data: Annotated[
        Callable[[int, HistorySchema | HistoryEditableSchema], HistorySchema],
        Depends(get_post_history_data),
    ],
    update_profile_data: Annotated[
        Callable[[UserDataEditableSchema, PhoneNumberSchema], UserDataSchema | None],
        Depends(get_update_profile_data_by_phone_number),
    ],
    update_loan_close_date: Annotated[
        Callable[[str, date], HistorySchema | None], Depends(get_update_loan_close_date)
    ],
) -> None:
    # Проверка существования клиента в БД по номеру телефона
    client = get_client_by_number(body.phone)

    # Клиента нет в БД
    if client is None:
        if body.profile is None:
            if body.loan_entry is not None:
                raise HTTPException(
                    status_code=status.HTTP_404_NOT_FOUND,
                    detail="Указанный пользователь не существует - невозможно "
                    "добавить запись кредитной истории",
                )
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Не переданы данные для создания профиля и кредитной истории",
            )
        # Сохранение нового пользователя в БД
        try:
            new_client = post_profile_data(body.profile, body.phone)
        except Exception as err:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail=f"Не удалось создать профиль клиента: {err}",
            ) from err
        # Сохранение переданной истории в БД
        if body.loan_entry is not None:
            try:
                post_history_data(new_client.id, body.loan_entry)
            except Exception as err:
                raise HTTPException(
                    status_code=status.HTTP_400_BAD_REQUEST,
                    detail=f"Не удалось создать запись кредитной истории: {err}",
                ) from err
        response.status_code = status.HTTP_201_CREATED

    #  Клиент существует в БД
    else:
        # Обновление данных профиля
        if body.profile is not None:
            try:
                update_profile_data(body.profile, body.phone)
            except Exception as err:
                raise HTTPException(
                    status_code=status.HTTP_400_BAD_REQUEST,
                    detail=f"Не удалось обновить \
                                    данные профиля: {err}",
                ) from err
            response.status_code = status.HTTP_200_OK
        # Обновление данных кредитной истории
        if body.loan_entry is not None:
            loan_exists_check = get_history_by_loan_id(body.loan_entry.loan_id)
            # Обновление существующей записи кредитной истории, (status, close_date)
            if loan_exists_check:
                if body.loan_entry.status is ProductStatuses.OPEN:
                    raise HTTPException(
                        status_code=status.HTTP_400_BAD_REQUEST,
                        detail="Невозможно обновить статус записи кредитной истории "
                        "на Открытый",
                    )
                if body.loan_entry.close_date is None:
                    raise HTTPException(
                        status_code=status.HTTP_400_BAD_REQUEST,
                        detail="Не указана дата закрытия кредита",
                    )
                try:
                    update_loan_close_date(
                        body.loan_entry.loan_id,
                        body.loan_entry.close_date,
                    )
                except Exception as err:
                    raise HTTPException(
                        status_code=status.HTTP_400_BAD_REQUEST,
                        detail=f"Не удалось обновить данные записи кредитной \
                                    истории: {err}",
                    ) from err
                response.status_code = status.HTTP_200_OK
            # Создание новой записи кредитной истории
            else:
                try:
                    post_history_data(client.id, body.loan_entry)
                except Exception as err:
                    raise HTTPException(
                        status_code=status.HTTP_400_BAD_REQUEST,
                        detail=f"Не удалось создать обновить данные \
                        записи кредитной истории: {err}",
                    ) from err
                response.status_code = status.HTTP_201_CREATED
    return
