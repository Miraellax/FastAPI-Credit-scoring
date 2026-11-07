from collections.abc import Callable
from typing import Annotated

from fastapi import APIRouter, Depends, HTTPException, Response, status
from pydantic import ValidationError

from .domain.schema import (
    GetUserDataResult,
    PutUserDataRequest,
    PutUserDataResponse,
)
from .domain.schema import History as HistorySchema
from .domain.schema import HistoryEditable as HistoryEditableSchema
from .domain.schema import PhoneNumber as PhoneNumberSchema
from .domain.schema import UserData as UserDataSchema
from .domain.schema import UserDataEditable as UserDataEditableSchema
from .domain.service import (
    get_create_or_update_history_data,
    get_create_profile_and_history,
    get_get_client_by_phone,
    get_get_client_history,
    get_update_profile_data_by_phone,
)

router = APIRouter(prefix="/api/user-data", tags=["User Data"])


@router.get("/", response_model=GetUserDataResult)
async def get_user_data(
    phone: str,
    get_client_by_phone: Annotated[
        Callable[[PhoneNumberSchema], UserDataSchema | None],
        Depends(get_get_client_by_phone),
    ],
    get_client_history: Annotated[
        Callable[[int], list[HistorySchema]], Depends(get_get_client_history)
    ],
) -> GetUserDataResult:
    """
    Получение данных профиля клиента и записей его кредитной истории.

    Args:
        phone (str): Номер телефона клиента.
        get_client_by_phone (Annotated[ Callable[[PhoneNumberSchema], \
            UserDataSchema  |  None], Depends): \
                Метод для получения данных клиента по номеру телефона \
                (с разрешением зависимостей).
        get_client_history (Annotated[ Callable[[int], list[HistorySchema]], Depends): \
                Метод для получения кредитной истории клиента \
                (с разрешением зависимостей).

    Raises:
        HTTPException: Ошибки валидации номера телефона (см. PhoneNumber).
        HTTPException: Клиент с указанным номером телефона не найден.

    Returns:
        GetUserDataResult: Профиль клиента, данные кредитной истории клиента.
    """
    # Проверка номера телефона
    try:
        phone_number = PhoneNumberSchema(phone_number=phone)
    except ValidationError as e:
        raise HTTPException(status_code=422, detail=e.errors()[0]["msg"]) from e

    # Получение данных профиля клиента
    client_data = get_client_by_phone(phone_number)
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
async def create_or_update_user_data(
    body: PutUserDataRequest,
    response: Response,
    create_profile_and_history: Annotated[
        Callable[
            [PhoneNumberSchema, UserDataEditableSchema | None, HistorySchema | None],
            tuple[UserDataSchema, HistorySchema | None],
        ],
        Depends(get_create_profile_and_history),
    ],
    get_client_by_phone: Annotated[
        Callable[[PhoneNumberSchema], UserDataSchema | None],
        Depends(get_get_client_by_phone),
    ],
    update_profile_data: Annotated[
        Callable[[UserDataEditableSchema, PhoneNumberSchema], UserDataSchema | None],
        Depends(get_update_profile_data_by_phone),
    ],
    create_or_update_history_data: Annotated[
        Callable[
            [HistorySchema | HistoryEditableSchema, int], tuple[int, HistorySchema]
        ],
        Depends(get_create_or_update_history_data),
    ],
) -> PutUserDataResponse:
    """
    Создание или обновление данных профиля клиента и \
        данных кредитной истории клиента по номеру телефона.

    Args:
        body (PutUserDataRequest): Номер телефона, данные профиля клиента и \
            данные кредитной истории.
        response (Response): Объект ответа эндпоинта.
        create_profile_and_history: Метод для создания профиля клиента и \
            кредитной истории (с разрешением зависимостей).
        get_client_by_phone: Метод проверки существования клиента \
            (с разрешением зависимостей).
        update_profile_data: Метод обновления данных профиля клиента \
            (с разрешением зависимостей).
        create_or_update_history_data: Метод создания или обновления \
            данных кредитной истории (с разрешением зависимостей).

    Raises:
        HTTPException: Произошла ошибка при создании/обновлении \
            профиля/кредитной истории.

    Returns:
        PutUserDataResponse: Созданный/обновленный профиль клиента и/или \
            созданная/обновленная запись кредитной истории.
    """
    # Проверка существования клиента в БД по номеру телефона
    client = get_client_by_phone(body.phone)

    # Клиента нет в БД
    if client is None:
        try:
            loan_entry = None
            if body.loan_entry is not None:
                loan_entry = HistorySchema.model_validate(body.loan_entry)
            new_client, new_history = create_profile_and_history(
                body.phone, body.profile, loan_entry
            )
        except Exception as err:
            status_code = (
                status.HTTP_404_NOT_FOUND
                if isinstance(err, KeyError)
                else status.HTTP_400_BAD_REQUEST
            )
            raise HTTPException(
                status_code=status_code,
                detail=str(err),
            ) from err

        response.status_code = status.HTTP_201_CREATED
        return PutUserDataResponse(profile=new_client, history=new_history)

    # Клиент существует в БД
    try:
        new_client = None  # type: ignore[assignment]
        new_history = None

        if body.profile is not None:
            new_client = update_profile_data(body.profile, body.phone)  # type: ignore[assignment]
            response.status_code = status.HTTP_200_OK

        if body.loan_entry is not None:
            loan_entry = HistoryEditableSchema.model_validate(body.loan_entry)  # type: ignore[assignment]
            status_code, new_history = create_or_update_history_data(
                loan_entry,  # type: ignore[arg-type]
                client.id,
            )
            response.status_code = status_code
        return PutUserDataResponse(profile=new_client, history=new_history)

    except Exception as err:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(err),
        ) from err
