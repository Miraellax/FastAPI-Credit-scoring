## Установка зависимостей
Список зависимостей для сервиса `flow-selection-service` расположен по пути `homework/services/flow-selection-service/poetry.lock`.

Для установки зависимостей необходимо:

0. Создать виртуальное окружение (Python >= 3.13), установить Poetry.
1. Cпуститься из корня проекта в директорию сервиса -  `cd .\services\flow-selection-service\`
2. Выполнить команду установки `poetry install`.

Сервис использует Python версии 3.13.15.

## Настройка окружения
Для конфигурации подключения к сервису данных `user-data-service` создан файл `config.yaml` формата:

```
data_service:
  base_url: "http://user-data-service:8002"
  timeout: 5
  retries:
    max_attempts: 2
    delay: 1
redis:
  host: "redis"
  port: 6379
  password: "shift_password"
  cache_ttl: 60
```

"База данных" клиентов для проверки статуса pioneer/repeater хранится в памяти сервиса `user-data-service`.

Списки продуктов repeater/pioneer кэшируются с помощью Redis, при недоступноси сервиса - будут запрашиваться из user-data-service. Факт недоступности Redis фиксируется в логах, но не останавливает работу приложения.

Пример кэшируемых списков продуктов:

![alt text](docs/redis_cache_example.PNG)

Для корректной работы необходимо запустить сервис данных следующим образом в отдельном терминале:
1. Спуститься из корня проекта в директорию сервиса - `cd .\services\user-data-service\`
2. Выполнить команду `poetry run uvicorn src.app.service:app --port 8002`.

## Запуск сервиса
Сервис может быть запущен с помощью команд в консоли, необходимо:
1. Спуститься из корня проекта в директорию сервиса - `cd .\services\flow-selection-service\`
2. Выполнить команду `poetry run uvicorn src.app.service:app --port 8000`.

![alt text](docs/service_console_launch.png)


## Работа сервиса
В сервисе разработан один эндпоинт для проверки статуса клиента - `POST api/products`, принимающий данные клиента (сейчас - номер телефона) в теле запроса.

Запрос к сервису данных `user-data-service` проверяет наличие клиента в базе и возвращает список соответствующих статусу продуктов из локального хранилища. Переданный профиль клиента сохраняется в локальное хранилище сервиса данных.

Ошибки при запросе к сервису данных логируются в `log.log`.

Пример запроса "Pioneer" клиента, возвращается список продуктов:
```
curl -X 'POST' \
  'http://127.0.0.1:8000/api/products/' \
  -H 'accept: */*' \
  -H 'Content-Type: application/json' \
  -d '{
  "phone": {
    "phone_number": "70000000009"
  }
}'
```
Code:	`200`

Response body:
```
{
  "flow_type": "Pioneer",
  "available_products": [
    {
      "name": "MicroLoan",
      "max_amount": 3000000,
      "term_days": 30,
      "interest_rate_daily": "2.0",
      "id": 0
    },
    {
      "name": "QuickMoney",
      "max_amount": 1500000,
      "term_days": 15,
      "interest_rate_daily": "2.5",
      "id": 1
    },
    {
      "name": "ConsumerLoan",
      "max_amount": 50000000,
      "term_days": 90,
      "interest_rate_daily": "1.5",
      "id": 2
    }
  ]
}
```

___
Пример запроса "Repeater" клиента:
```
curl -X 'POST' \
  'http://127.0.0.1:8000/api/products/' \
  -H 'accept: */*' \
  -H 'Content-Type: application/json' \
  -d '{
  "phone": {
    "phone_number": "70000000000"
  }
}'
```

Code:	`200`

Response body:
```
{
  "flow_type": "Repeater",
  "available_products": [
    {
      "name": "LoyaltyLoan",
      "max_amount": 50000,
      "term_days": 60,
      "interest_rate_daily": "1.8",
      "id": 0
    },
    {
      "name": "AdvantagePlus",
      "max_amount": 120000,
      "term_days": 90,
      "interest_rate_daily": "1.6",
      "id": 1
    },
    {
      "name": "PrimeCredit",
      "max_amount": 150000,
      "term_days": 120,
      "interest_rate_daily": "1.4",
      "id": 2
    }
  ]
}
```

___
Предусмотрены проверки формата номера телефона клиента с помощью Pydantic модели:

1. Номер состоит из цифр
```
curl -X 'POST' \
  'http://127.0.0.1:8000/api/products/' \
  -H 'accept: */*' \
  -H 'Content-Type: application/json' \
  -d '{
  "phone": {
    "phone_number": "aboba"
  }
}'
```

Code: `422`

Response body:
```
{
  "detail": [
    {
      "type": "value_error",
      "loc": [
        "body",
        "client",
        "phone"
      ],
      "msg": "Value error, Номер должен состоять только из цифр",
      "input": {
        "phone_number": "aboba"
      },
      "ctx": {
        "error": {}
      }
    }
  ]
}
```

___
2. Номер начинается на "7"
```
curl -X 'POST' \
  'http://127.0.0.1:8000/api/products/' \
  -H 'accept: */*' \
  -H 'Content-Type: application/json' \
  -d '{
  "phone": {
    "phone_number": "80123456789"
  }
}'
```

Code: `422`

Response body:
```
{
  "detail": [
    {
      "type": "value_error",
      "loc": [
        "body",
        "client",
        "phone"
      ],
      "msg": "Value error, Номер должен начинаться на \"7\"",
      "input": {
        "phone_number": "80123456789"
      },
      "ctx": {
        "error": {}
      }
    }
  ]
}
```

___
3. Длина номера - 11 цифр
```
curl -X 'POST' \
  'http://127.0.0.1:8000/api/products/' \
  -H 'accept: */*' \
  -H 'Content-Type: application/json' \
  -d '{
  "phone": {
    "phone_number": "7123"
  }
}'
```

Code: `422`

Response body:
```
curl -X 'POST' \
  'http://127.0.0.1:8000/api/products/' \
  -H 'accept: */*' \
  -H 'Content-Type: application/json' \
  -d '{
  "client": {
    "age": 20,
    "monthly_income": 1000,
    "employment_type": "Full_time",
    "has_property": true,
    "phone": {
      "phone_number": "7123"
    }
  }
}'
```

## Тестирование
Созданы юнит-тесты, включающие в себя проверку корректности:
- валидации Pydantic схем
- работы DAO функций для работы с сервисом данных
- работы сервисной функции для определения потока pioneer/repeater
- работы сервисной функции для определения доступных продуктов для потока

Созданы интеграционные тесты для проверки потоков pioneer/repeater, неккоректного ввода номера телефона и недоступности сервера данных.

Фикстуры для тестовых баз данных в памяти, Redis и тестовый клиент для интеграционных тестов вынесены в conftest.py.

Результаты тестирования и отчет покрытия кода:

![alt text](docs/5062_2_test_coverage_report.png)
