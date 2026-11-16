## Установка зависимостей
Список зависимостей для сервиса `scoring-service` расположен по пути `homework/services/scoring-service/poetry.lock`.

Для установки зависимостей необходимо:

0. Создать виртуальное окружение (Python >= 3.13), установить Poetry.
1. Cпуститься из корня проекта в директорию сервиса - `cd .\services\scoring-service\`
2. Выполнить команду установки `poetry install`.

Сервис использует Python версии 3.13.15.

## Настройка окружения
Для конфигурации подключения к сервису данных `user-data-service` создан файл `config.yaml` формата:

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

"База данных" клиентов для проверки статуса pioneer/repeater хранится в памяти сервиса `user-data-service`.

Для общения с сервисом данных используется Kafka с указанным топиком.

Для корректной работы необходимо запустить сервис данных в Docker-compose или следующим образом в отдельном терминале:
1. Спуститься из корня проекта в директорию сервиса - `cd .\services\user-data-service\`
2. Выполнить команду `poetry run uvicorn src.app.service:app --port 8002`.


## Запуск сервиса
Сервис может быть запущен с помощью команд в консоли, необходимо:
1. Спуститься из корня проекта в директорию сервиса - `cd .\services\scoring-service\`
2. Выполнить команду `poetry run uvicorn src.app.service:app --port 8001`.

![alt text](docs/service_console_launch.png)

Также сервис может быть запущен как часть системы в Docker:
1. Из корня проекта запустить команду `docker-compose up --build`

![alt text](docs/docker_compose_result.PNG)

## Работа сервиса
### Pioneer
В сервисе разработан эндпоинт для выполнения скоринга "Pioneer" клиента и выбора для него продукта из переданных - `POST api/scoring/pioneer`, принимающий данные клиента и список продуктов в теле запроса.

Данные клиента запрашиваются из сервиса `user-data-service`. По набору правил (ScoringRule) выполняется оценка клиента - при достаточном количестве баллов определяются доступные клиенту продукты. Если доступных продуктов в списке предоставленных нет или клиент не прошел оценку - сделка не состоится, клиент не сохраняется в базу данных. В обратном случае выбирается наилучший продукт из предоставленных и данные клиента сохраняются в базу данных через сервис `user-data-service`.

Для создания новых историй и профилей клиентов используется Kafka - продъсер сообщений из `scoring-service` в топик `scoring_results` отправляет тело запроса с данными истории и клиента:

![alt text](docs/kafka_message.PNG)

Пример создаваемого сообщения в логах сервиса:

![alt text](docs/kafka_produced_message_example.PNG)

Ошибки при запросе к сервису данных логируются в `log.log`.

___
Пример успешного запроса скоринга "Pioneer" клиента, возвращается статус сделки "Accepted" и лучший из доступных продуктов:
```
curl -X 'POST' \
  'http://127.0.0.1:8000/api/scoring/pioneer' \
  -H 'accept: */*' \
  -H 'Content-Type: application/json' \
  -d '{
  "user_data": {
    "phone": {
      "phone_number": "70000000001"
    },
    "age": 20,
    "monthly_income": 50000,
    "employment_type": "Full_time",
    "has_property": true
  },
  "products": [
    {
      "name": "MicroLoan",
      "max_amount": 3000000,
      "term_days": 30,
      "interest_rate_daily": 2.0,
      "id": 0
    },
    {
      "name": "QuickMoney",
      "max_amount": 1500000,
      "term_days": 15,
      "interest_rate_daily": 2.5,
      "id": 1
    },
    {
      "name": "ConsumerLoan",
      "max_amount": 50000000,
      "term_days": 90,
      "interest_rate_daily": 1.5,
      "id": 2
    }
  ]
}'
```

Code:	`200`

Response body:
```
{
  "decision": "Accepted",
  "product": {
    "name": "ConsumerLoan",
    "max_amount": 50000000,
    "term_days": 90,
    "interest_rate_daily": "1.5",
    "id": 2
  }
}
```

___
Пример неудачного запроса скоринга, возвращается статус "Rejected" без продукта:
```
curl -X 'POST' \
  'http://127.0.0.1:8000/api/scoring/pioneer' \
  -H 'accept: */*' \
  -H 'Content-Type: application/json' \
  -d '{
  "user_data": {
    "phone": {
      "phone_number": "70000000032"
    },
    "age": 1,
    "monthly_income": 1,
    "employment_type": "Unemployed",
    "has_property": true
  },
  "products": [
    {
      "name": "ConsumerLoan",
      "max_amount": 50000000,
      "term_days": 90,
      "interest_rate_daily": 1.5,
      "id": 2
    }
  ]
}'
```
Code: `200`

Response body:
```
{
  "decision": "Rejected",
  "product": null
}
```

___
Предусмотрены проверки формата номера телефона клиента с помощью Pydantic модели (аналогично сервису flow-selection-service):
```
curl -X 'POST' \
  'http://127.0.0.1:8000/api/scoring/pioneer' \
  -H 'accept: */*' \
  -H 'Content-Type: application/json' \
  -d '{
  "user_data": {
    "phone": {
      "phone_number": "aboba"
    },
    "age": 1,
    "monthly_income": 1,
    "employment_type": "Unemployed",
    "has_property": true
  },
  "products": []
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
        "user_data",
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
Предусмотрена проверка возраста и дохода клиента (положительные):
```
curl -X 'POST' \
  'http://127.0.0.1:8000/api/scoring/pioneer' \
  -H 'accept: */*' \
  -H 'Content-Type: application/json' \
  -d '{
  "user_data": {
    "phone": {
      "phone_number": "70000000032"
    },
    "age": 1,
    "monthly_income": 0,
    "employment_type": "Unemployed",
    "has_property": true
  },
  "products": []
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
        "user_data"
      ],
      "msg": "Value error, Ежемесячный доход должен быть положительным числом",
      "input": {
        "phone": {
          "phone_number": "70000000032"
        },
        "age": 1,
        "monthly_income": 0,
        "employment_type": "Unemployed",
        "has_property": true
      },
      "ctx": {
        "error": {}
      }
    }
  ]
}
```

### Repeater
В сервисе разработан эндпоинт для выполнения скоринга "Repeater" клиента и выбора для него продукта из переданных - `POST api/scoring/repeater`, принимающий номер телефона клиента и список продуктов в теле запроса.

Данные клиента запрашиваются из сервиса `user-data-service`. 
Аналогично "Pioneer" клиентам, "Repeater" клиенты оцениваются с помощью набора правил (ScoringRule), продукт выбирается из доступных по указанным критериям. Набор правил отличается - нет правил мгновенного отказа кроме возраста. При успешной выдаче кредита - данные кредита (включая id владельца) сохраняются в "базу данных" через сервис `user-data-service`. Эта база в дальнейшем используется для оценки кредитной истории клиента - новый кредит выдается только если у клиента нет просроченных или открытых более 180 дней кредитов.

Если клиента с указанным номером нет в базе данных - выдается ошибка 404. При ошибке валидации номера телефона или возраста клиента, аналогично "Pioneer" клиенту - выдается ошибка 422.

Пример успешного запроса скоринга "Repeater" клиента, возвращается статус сделки "Accepted" и лучший из доступных продуктов:
```
curl -X 'POST' \
  'http://127.0.0.1:8000/api/scoring/repeater' \
  -H 'accept: */*' \
  -H 'Content-Type: application/json' \
  -d '{
  "phone_number": {
    "phone_number": "70000000000"
  },
  "products": [
    {
      "name": "LoyaltyLoan",
      "max_amount": 50000,
      "term_days": 60,
      "interest_rate_daily": 1.8,
      "id": 0
    },
    {
      "name": "AdvantagePlus",
      "max_amount": 120000,
      "term_days": 90,
      "interest_rate_daily": 1.6,
      "id": 1
    },
    {
      "name": "PrimeCredit",
      "max_amount": 150000,
      "term_days": 120,
      "interest_rate_daily": 1.4,
      "id": 2
    }
  ]
}'
```

Code: `200`

Response code:
```
{
  "decision": "Accepted",
  "product": {
    "name": "PrimeCredit",
    "max_amount": 150000,
    "term_days": 120,
    "interest_rate_daily": "1.4",
    "id": 2
  }
}
```

___
Пример неудачного выполнения того же запроса скоринга, возвращается статус "Rejected" без продукта (тот же клиент, после выдачи прошлого кредита имеет незакрытый кредит):

Code: `200`

Response body:
```
{
  "decision": "Rejected",
  "product": null
}
```

## Тестирование
Созданы юнит-тесты, включающие в себя проверку корректности:
- валидации Pydantic схем
- работы DAO функций для работы с БД в памяти сервиса данных
- работы функций скоринга и определения лучшего продукта repeater/pioneer клиентов

Созданы интеграционные тесты для проверки статуса скоринга accepted/rejected, неккоректного ввода данных для pioneer/repeater клиентов и недоступности сервера данных.

Фикстуры для тестовых баз данных в памяти и тестовый клиент для интеграционных тестов вынесены в conftest.py.

Результаты тестирования и отчет покрытия кода:

![alt text](docs/5011_test_coverage_report_scoring.PNG)
