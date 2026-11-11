import logging
from collections.abc import Callable, Coroutine, Sequence
from datetime import date
from typing import Annotated, Any

from fastapi import APIRouter, Depends, HTTPException, Response, status
from opentelemetry import trace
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

tracer = trace.get_tracer(__name__)
logger = logging.getLogger(__name__)

router = APIRouter(prefix="/api/user-data", tags=["User Data"])


@router.get("", response_model=GetUserDataResult)
async def get_user_data(
    phone: str,
    get_client_by_number: Annotated[
        Callable[[PhoneNumberSchema], Coroutine[Any, Any, UserDataSchema | None]],
        Depends(get_get_client_by_number),
    ],
    get_client_history: Annotated[
        Callable[[int], Coroutine[Any, Any, Sequence[HistorySchema]]],
        Depends(get_get_client_history),
    ],
) -> GetUserDataResult:
    endpoint_data = "GET /api/user-data/"
    with tracer.start_as_current_span("get_user_data") as span:
        span.set_attribute("endpoint", endpoint_data)
        span.add_event("getting_user_data")

        # Проверка номера телефона
        try:
            phone_number = PhoneNumberSchema(phone_number=phone)
        except ValidationError as err:
            status_code = status.HTTP_422_UNPROCESSABLE_CONTENT
            msg = err.errors()[0]["msg"]

            logger.error(
                f"{endpoint_data} phone_number={phone} "
                + f"status={status_code} msg={msg}"
            )
            raise HTTPException(status_code=status_code, detail=msg) from err

        # Получение данных профиля клиента
        client_data = await get_client_by_number(phone_number)
        if client_data is None:
            status_code = status.HTTP_404_NOT_FOUND
            msg = "Клиент с указанным номером телефона не найден"

            logger.error(
                f"{endpoint_data} phone_number={phone} "
                + f"status={status_code} msg={msg}"
            )
            raise HTTPException(
                status_code=status_code,
                detail=msg,
            )

        # Получение истории клиента
        client_history = await get_client_history(client_data.id)

        result = GetUserDataResult(client=client_data, history=client_history)

        return result  # noqa: RET504


@router.put("", response_model=None)
async def put_user_data(
    body: PutUserDataRequest,
    response: Response,
    get_client_by_number: Annotated[
        Callable[[PhoneNumberSchema], Coroutine[Any, Any, UserDataSchema | None]],
        Depends(get_get_client_by_number),
    ],
    get_history_by_loan_id: Annotated[
        Callable[[str], Coroutine[Any, Any, HistorySchema | None]],
        Depends(get_get_history_by_loan_id),
    ],
    post_profile_data: Annotated[
        Callable[
            [UserDataEditableSchema, PhoneNumberSchema],
            Coroutine[Any, Any, UserDataSchema],
        ],
        Depends(get_post_profile_data),
    ],
    post_history_data: Annotated[
        Callable[
            [int, HistorySchema | HistoryEditableSchema],
            Coroutine[Any, Any, HistorySchema],
        ],
        Depends(get_post_history_data),
    ],
    update_profile_data: Annotated[
        Callable[
            [UserDataEditableSchema, PhoneNumberSchema],
            Coroutine[Any, Any, UserDataSchema | None],
        ],
        Depends(get_update_profile_data_by_phone_number),
    ],
    update_loan_close_date: Annotated[
        Callable[[str, date], Coroutine[Any, Any, HistorySchema | None]],
        Depends(get_update_loan_close_date),
    ],
) -> None:
    endpoint_data = "PUT /api/user-data/"
    logger.info(f"{endpoint_data} phone_number={body.phone} " + f"bod={body}")

    with tracer.start_as_current_span("put_user_data") as span:
        span.set_attribute("endpoint", endpoint_data)
        span.add_event("putting_user_data")

        # Проверка существования клиента в БД по номеру телефона
        client = await get_client_by_number(body.phone)

        # Клиента нет в БД
        if client is None:
            if body.profile is None:
                if body.loan_entry is not None:
                    status_code = status.HTTP_404_NOT_FOUND
                    msg = (
                        "Указанный пользователь не существует - невозможно добавить "
                        + "запись кредитной истории"
                    )

                    logger.error(
                        f"{endpoint_data} phone_number={body.phone} "
                        + f"status={status_code} msg={msg}"
                    )
                    raise HTTPException(
                        status_code=status_code,
                        detail=msg,
                    )
                status_code = status.HTTP_400_BAD_REQUEST
                msg = "Не переданы данные для создания профиля и кредитной истории"

                logger.error(
                    f"{endpoint_data} phone_number={body.phone} "
                    + f"status={status_code} msg={msg}"
                )
                raise HTTPException(
                    status_code=status_code,
                    detail=msg,
                )
            # Сохранение нового пользователя в БД
            try:
                new_client = await post_profile_data(body.profile, body.phone)
            except Exception as err:
                status_code = status.HTTP_400_BAD_REQUEST
                msg = f"Не удалось создать профиль клиента: {type(err).__name__} {err}"

                logger.error(
                    f"{endpoint_data} phone_number={body.phone} "
                    + f"status={status_code} msg={msg}"
                )
                raise HTTPException(
                    status_code=status_code,
                    detail=msg,
                ) from err
            # Сохранение переданной истории в БД
            if body.loan_entry is not None:
                try:
                    await post_history_data(new_client.id, body.loan_entry)
                except Exception as err:
                    status_code = status.HTTP_400_BAD_REQUEST
                    msg = f"Не удалось создать запись кредитной истории: {err}"

                    logger.error(
                        f"{endpoint_data} phone_number={body.phone} "
                        + f"status={status_code} msg={msg}"
                    )
                    raise HTTPException(
                        status_code=status_code,
                        detail=msg,
                    ) from err
            response.status_code = status.HTTP_201_CREATED

        #  Клиент существует в БД
        else:
            # Обновление данных профиля
            if body.profile is not None:
                try:
                    await update_profile_data(body.profile, body.phone)
                except Exception as err:
                    status_code = status.HTTP_400_BAD_REQUEST
                    msg = f"Не удалось обновить данные профиля: {err}"

                    logger.error(
                        f"{endpoint_data} phone_number={body.phone} "
                        + f"status={status_code} msg={msg}"
                    )
                    raise HTTPException(
                        status_code=status_code,
                        detail=msg,
                    ) from err
                response.status_code = status.HTTP_200_OK
            # Обновление данных кредитной истории
            if body.loan_entry is not None:
                loan_exists_check = await get_history_by_loan_id(
                    body.loan_entry.loan_id
                )
                # Обновление существующей записи кредитной истории, (status, close_date)
                if loan_exists_check:
                    if body.loan_entry.status is ProductStatuses.OPEN:
                        status_code = status.HTTP_400_BAD_REQUEST
                        msg = (
                            "Невозможно обновить статус записи кредитной истории "
                            + "на Открытый"
                        )

                        logger.error(
                            f"{endpoint_data} phone_number={body.phone} "
                            + f"status={status_code} msg={msg}"
                        )
                        raise HTTPException(
                            status_code=status_code,
                            detail=msg,
                        )
                    if body.loan_entry.close_date is None:
                        status_code = status.HTTP_400_BAD_REQUEST
                        msg = "Не указана дата закрытия кредита"

                        logger.error(
                            f"{endpoint_data} phone_number={body.phone} "
                            + f"status={status_code} msg={msg}"
                        )
                        raise HTTPException(
                            status_code=status_code,
                            detail=msg,
                        )
                    try:
                        await update_loan_close_date(
                            body.loan_entry.loan_id,
                            body.loan_entry.close_date,
                        )
                    except Exception as err:
                        status_code = status.HTTP_400_BAD_REQUEST
                        msg = f"Не удалось обновить данные записи кредитной истории: \
                            {err}"

                        logger.error(
                            f"{endpoint_data} phone_number={body.phone} "
                            + f"status={status_code} msg={msg}"
                        )
                        raise HTTPException(
                            status_code=status_code,
                            detail=msg,
                        ) from err
                    response.status_code = status.HTTP_200_OK
                # Создание новой записи кредитной истории
                else:
                    try:
                        await post_history_data(client.id, body.loan_entry)
                    except Exception as err:
                        status_code = status.HTTP_400_BAD_REQUEST
                        msg = f"Не удалось обновить данные записи кредитной истории: \
                            {err}"

                        logger.error(
                            f"{endpoint_data} phone_number={body.phone} "
                            + f"status={status_code} msg={msg}"
                        )
                        raise HTTPException(
                            status_code=status_code,
                            detail=msg,
                        ) from err
                    response.status_code = status.HTTP_201_CREATED
        return
