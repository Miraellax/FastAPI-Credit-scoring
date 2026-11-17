from collections.abc import Callable
from logging import getLogger
from typing import Annotated

from fastapi import APIRouter, Depends, HTTPException, Response, status
from pydantic import ValidationError

from src.app.api.user_data.domain.schema import (
    GetUserDataResult,
    PutUserDataRequest,
    PutUserDataResponse,
)
from src.app.api.user_data.domain.schema import History as HistorySchema
from src.app.api.user_data.domain.schema import HistoryEditable as HistoryEditableSchema
from src.app.api.user_data.domain.schema import PhoneNumber as PhoneNumberSchema
from src.app.api.user_data.domain.schema import UserData as UserDataSchema
from src.app.api.user_data.domain.schema import (
    UserDataEditable as UserDataEditableSchema,
)
from src.app.api.user_data.domain.service import (
    get_create_or_update_history_data,
    get_create_profile_and_history,
    get_get_client_by_phone,
    get_get_client_history,
    get_update_profile_data_by_phone,
)

logger = getLogger(__name__)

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

    Returns:
        Профиль клиента, кредитная история клиента.
    """
    endpoint_data = "GET /api/user-data/"

    # Проверка номера телефона
    try:
        phone_number = PhoneNumberSchema(phone_number=phone)
    except ValidationError as err:
        status_code = status.HTTP_422_UNPROCESSABLE_CONTENT
        msg = err.errors()[0]["msg"]
        logger.exception(f"{endpoint_data} phone_number={phone} status={status_code}")
        raise HTTPException(status_code=status_code, detail=msg) from err

    # Получение данных профиля клиента
    client_data = get_client_by_phone(phone_number)
    if client_data is None:
        status_code = status.HTTP_404_NOT_FOUND
        msg = "Клиент с указанным номером телефона не найден"

        logger.error(
            f"{endpoint_data} phone_number={phone} status={status_code} msg={msg}"
        )
        raise HTTPException(
            status_code=status_code,
            detail=msg,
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
    Создание или обновление профиля клиента и его кредитной истории по номеру телефона.

    Args:
        body (PutUserDataRequest): Данные для создания/обновления.

    Returns:
        Созданные/обновленные профиль клиента, запись кредитной истории.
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
