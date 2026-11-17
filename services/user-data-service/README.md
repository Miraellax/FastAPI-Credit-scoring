## Установка зависимостей
Список зависимостей для сервиса `user-data-service` расположен по пути `homework/services/user-data-service/poetry.lock`.

Для установки зависимостей необходимо:

0. Создать виртуальное окружение (Python >= 3.13), установить Poetry.
1. Cпуститься из корня проекта в директорию сервиса -  `cd .\services\user-data-service\`
2. Выполнить команду установки `poetry install`.

Сервис использует Python версии 3.13.15.

## Настройка окружения
Для настройки подключения к PostgreSQL **необходимо создать** `.env` файл в корне проекта (`\homework\.env`) со следующими значениями:

```
DB_USER=shift_user
DB_PASS=shift_password
DB_HOST=localhost
DB_PORT=5432
DB_NAME=data_service
```

Для подключения к базе данных необходимо поднять контейнер PostgreSQL - docker-compose для БД описан в файле `\homework\docker-compose.yaml`.

Перед запуском необходимо **применить миграции alembic** с помощью команды - `alembic upgrade head`.

Для конфигурации подключения к Kafka для получения данных для записи в бд создан файл `config.yaml` формата:

```
data_service:
  base_url: "http://127.0.0.1:8002"
  timeout: 5
  retries:
    max_attempts: 2
    delay: 1

kafka:
  bootstrap_server: "kafka:29092"
  topics:
    scoring_results: "scoring_results"
```

## Запуск сервиса
Сервис может быть запущен с помощью команд в консоли, необходимо:
1. Спуститься из корня проекта в директорию сервиса - `cd .\services\user-data-service\`
2. Выполнить команду `poetry run uvicorn src.app.service:app`.

![alt text](docs/service_console_launch.png)

Также сервис может быть запущен как часть системы в Docker:
1. Из корня проекта запустить команду `docker-compose up --build`
2. Применить миграции alembic с помощью команды `alembic upgrade head`.

![alt text](docs/docker_compose_result.PNG)

## Работа сервиса
Сервис создает консьюмера Kafka для чтения сообщений в топике `scoring_result` и ожидает в сообщениях данные для создания клиентов и кредитной истории от сервиса `scoring-service` следующего формата:

![alt text](docs/kafka_message.PNG)

Пример получаемого сообщения в логах:

![alt text](docs/kafka_consumed_message_example.PNG)

### GET /user-data?phone=79123456789
Эндпоинт возвращает полные данные пользователя: профиль и список истории займов по номеру телефона, передаваемом в query параметре запроса.

Пример успешного запроса клиента (существует в БД):
```
curl -X 'GET' \
  'http://127.0.0.1:8000/api/user-data/?phone=70000000000' \
  -H 'accept: */*'
```

Code:	`200`

Response body:
```
{
  "client": {
    "age": 28,
    "monthly_income": 45000,
    "employment_type": "Full_time",
    "has_property": true,
    "phone": {
      "phone_number": "70000000000"
    },
    "id": 1
  },
  "history": [
    {
      "loan_id": "loan_70000000000_20260930000000",
      "status": "closed",
      "close_date": "2026-10-01",
      "owner_id": 1,
      "product_name": "PrimeCredit",
      "amount": 150000,
      "issue_date": "2026-09-30",
      "term_days": 120
    }
  ]
}
```

___
Пример неудачного запроса клиента (не существует):
```
curl -X 'GET' \
  'http://127.0.0.1:8000/api/user-data/?phone=71000000000' \
  -H 'accept: */*'
```
Code: `404`

Response body:
```
{
  "detail": "Клиент с указанным номером телефона не найден"
}
```

### PUT /user-data
Эндпоинт принимает JSON тело формата:
```
{
  "phone": {
    "phone_number": "string"
  },
  "profile": {
    "age": 0,
    "monthly_income": 0,
    "employment_type": "Full_time",
    "has_property": true
  },
  "loan_entry": {
    "loan_id": "string",
    "status": "string",
    "close_date": "2026-10-12",
    "owner_id": 0,
    "product_name": "string",
    "amount": 0,
    "issue_date": "2026-10-12",
    "term_days": 0
  }
}
```

Поля `profile` и `loan_entry` опциональны и могут не передаваться в запросе одновременно (хотя бы одно должно присутствовать), например:
```
{
  "phone": {
    "phone_number": "..."
  },
  "profile": {
    ...
  }
}
```
или
```
{
  "phone": {
    "phone_number": "..."
  },
  "loan_entry": {
    ...
  }
}
```

Поле `profile` принимает только изменяемые параметры пользователя, не включая id и номер телефона.

Поле `loan_entry` принимает все поля передаваемой кредитной истории для ее сохранения в БД, для обновления статуса кредита с Открытого на Закрытый используется поле `close_date`, статус "closed" устанавливается автоматически.

### **Сценарии работы:**
**Сценарий 1: Создание/обновление профиля**
  
Если в запросе присутствует поле `profile`, профиль пользователя полностью обновляется. Если профиля не существует — создается новый с пустой историей. 

Передаваемая кредитная история (`loan_entry`) также сохраняется/обновляется для создаваемого/обновляемого профиля.

1) Пример создания пользователя (номера телефона нет в БД):
```
curl -X 'PUT' \
  'http://127.0.0.1:8000/api/user-data/' \
  -H 'accept: */*' \
  -H 'Content-Type: application/json' \
  -d '{
  "phone": {
    "phone_number": "79000000000"
  },
  "profile": {
    "age": 30,
    "monthly_income": 50000,
    "employment_type": "Full_time",
    "has_property": true
  }
}'
```

Code: `201` — если создан новый пользователь

Response body:

```
{
  "profile": {
    "age": 30,
    "monthly_income": 50000,
    "employment_type": "Full_time",
    "has_property": true,
    "phone": {
      "phone_number": "79000000000"
    },
    "id": 5
  },
  "history": null
}
```

___
2) Пример обновления пользователя (тот же номер телефона):
```
curl -X 'PUT' \
  'http://127.0.0.1:8000/api/user-data/' \
  -H 'accept: */*' \
  -H 'Content-Type: application/json' \
  -d '{
  "phone": {
    "phone_number": "79000000000"
  },
  "profile": {
    "age": 35,
    "monthly_income": 67000,
    "employment_type": "Unemployed",
    "has_property": true
  }
}'
```
Code: `200` — если обновлен существующий профиль

Response body:
```
{
  "profile": {
    "age": 35,
    "monthly_income": 67000,
    "employment_type": "Unemployed",
    "has_property": true,
    "phone": {
      "phone_number": "79000000000"
    },
    "id": 5
  },
  "history": null
}
```

___
**Сценарий 2: Добавление новой записи в историю**

Если в запросе присутствует поле `loan_entry` с **новым** `loan_id` (которого еще нет в истории), запись добавляется в список истории.

Пример создания новой записи кредитной истории:
```
 curl -X 'PUT' \
  'http://127.0.0.1:8000/api/user-data/' \
  -H 'accept: */*' \
  -H 'Content-Type: application/json' \
  -d '{
  "phone": {
    "phone_number": "79000000000"
  },
  "loan_entry": {
    "loan_id": "loan_79000000000_20261012000000",
    "status": "open",
    "close_date": null,
    "owner_id": -1,
    "product_name": "PrimeCredit",
    "amount": 6700,
    "issue_date": "2026-10-12",
    "term_days": 120
  }
}'
```

Code: `201`

Response body:
```
{
  "profile": null,
  "history": {
    "loan_id": "loan_79000000000_20261012000000",
    "status": "open",
    "close_date": null,
    "owner_id": 5,
    "product_name": "PrimeCredit",
    "amount": 6700,
    "issue_date": "2026-10-12",
    "term_days": 120
  }
}
```

___
Пример неудачного создания истории (пользователь с данным номером не существует в БД):
```
curl -X 'PUT' \
  'http://127.0.0.1:8000/api/user-data/' \
  -H 'accept: */*' \
  -H 'Content-Type: application/json' \
  -d '{
  "phone": {
    "phone_number": "78000000000"
  },
"loan_entry": {
    "loan_id": "loan_78000000000_20261012000000",
    "status": "open",
    "close_date": null,
    "owner_id": -1,
    "product_name": "PrimeCredit",
    "amount": 6700,
    "issue_date": "2026-10-12",
    "term_days": 120
  }
}'
```
Code: `404`

Response body:
```
{
  "detail": "'Указанный пользователь не существует - невозможно добавить запись кредитной истории'"
}
```

___
**Сценарий 3: Обновление статуса существующего займа**

Если в запросе присутствует поле `loan_entry` с **существующим** `loan_id`, найденная запись обновляется (изменение статуса с `"open"` на `"closed"` и установка `close_date`)

Пример успешного обновления кредитной истории:
```
curl -X 'PUT' \
  'http://127.0.0.1:8000/api/user-data/' \
  -H 'accept: */*' \
  -H 'Content-Type: application/json' \
  -d '{
  "phone": {
    "phone_number": "79000000000"
  },
  "loan_entry": {
    "loan_id": "loan_79000000000_20261012000000",
    "status": "closed",
    "close_date": "2027-10-12",
    "owner_id": -1,
    "product_name": "PrimeCredit",
    "amount": 6700,
    "issue_date": "2027-10-12",
    "term_days": 120
  }
}'
```

Code: `200`

Response body:
```
{
  "profile": null,
  "history": {
    "loan_id": "loan_79000000000_20261012000000",
    "status": "closed",
    "close_date": "2027-10-12",
    "owner_id": 5,
    "product_name": "PrimeCredit",
    "amount": 6700,
    "issue_date": "2026-10-12",
    "term_days": 120
  }
}
```

___
**Сценарий 4: Комбинированное обновление**

Можно одновременно обновить профиль и добавить/обновить запись истории.

Пример успешного обновления профиля и закрытия записи кредитной истории:
```
curl -X 'PUT' \
  'http://127.0.0.1:8000/api/user-data/' \
  -H 'accept: */*' \
  -H 'Content-Type: application/json' \
  -d '{
  "phone": {
    "phone_number": "79000000000"
  },
  "profile": {
    "age": 70,
    "monthly_income": 10,
    "employment_type": "Unemployed",
    "has_property": false
  },
  "loan_entry": {
    "loan_id": "loan_79000000000_20281113000000",
    "status": "open",
    "close_date": null,
    "owner_id": -1,
    "product_name": "PrimeCredit",
    "amount": 100000,
    "issue_date": "2028-11-13",
    "term_days": 120
  }
}'
```

Code: `200` или `201` (в зависимости от того, был ли пользователь или кредитная история созданы)

Response body:
```
{
  "profile": {
    "age": 70,
    "monthly_income": 10,
    "employment_type": "Unemployed",
    "has_property": false,
    "phone": {
      "phone_number": "79000000000"
    },
    "id": 5
  },
  "history": {
    "loan_id": "loan_79000000000_20281113000000",
    "status": "open",
    "close_date": null,
    "owner_id": 5,
    "product_name": "PrimeCredit",
    "amount": 100000,
    "issue_date": "2028-11-13",
    "term_days": 120
  }
}
```


## Тестирование
Созданы юнит-тесты, включающие в себя проверку корректности:
- валидации Pydantic схем номера телефона PhoneNumber, возраста клиента UserData, статуса и дат открытия/закрытия кредитной истории
- работы DAO функций для работы с БД в памяти
- работы функций создания/обновления профилей и записей кредитной истории
- работы консъюмера Kafka

Созданы интеграционные тесты для проверки сценариев создания/обновления данных и возможных кодов ошибки.

Фикстуры для инициализации тестовой PostreSQL базы данных и тестовый клиент для интеграционных тестов вынесены в conftest.py.

Для выполнения тестов необходимо поднять Docker контейнер Postgres с помощью `docker-compose up` по пути `services\user-data-service\src\tests\docker-compose.yaml`.

Результаты тестирования и отчет покрытия кода:

![alt text](docs/5043_2_test_coverage_report.PNG)
