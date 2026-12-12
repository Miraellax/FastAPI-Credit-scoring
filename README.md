## Стек технологий
* **Язык и фреймворк:** Python (3.13), FastAPI, Pydantic v2
* **Базы данных и кэш:** PostgreSQL, SQLAlchemy (async), Alembic, Redis
* **Очереди сообщений:** Apache Kafka (aiokafka)
* **Инфраструктура и деплой:** Docker, Kubernetes
* **Мониторинг и трейсинг:** Prometheus, Jaeger (OpenTelemetry)
* **Тестирование:** Pytest

## Описание проекта
Приложение предназначено для выдачи кредитных продуктов новым и текущим клиентам.

Система состоит из трех микросервисов:
 - flow-selection-service - определение типа клиента (новый, старый) и списка доступных кредитных продуктов
 - scoring-service - скоринг клиента, анализ данных профиля и кредитной истории для выбора кредита из подходящих
 - user-data-service - сервис данных приложения, работает с БД для сохранения данных клиентов и их кредитной истории

Подробное описание содержится в readme.md сервисов.

## Docker-compose

Создан docker-compose файл, содержащий следующие сервисы:
 - Kafka Zookeeper
 - Kafka
 - Kafka UI
 - PostgreSQL
 - Redis
 - Jaeger
 - Grafana

И микросервисы приложения:
 - flow-selection-service
 - scoring-service
 - user-data-service

## Запуск приложения
Для запуска приложения необходимо:
 1. Создать файл `.env` с параметрами:
 ```
    DB_USER=shift_user
    DB_PASSWORD=shift_password
    DB_HOST=localhost
    DB_PORT=5432
    DB_NAME=data_service
 ```
 2. Из корня репозитория выполнить команду `docker-compose up --build`.

 Результат запуска:

![alt text](docs/docker_compose_result.PNG)

## Gitlab CI/CD

Файл пайплайна `.gitlab-ci.yml` содержит 3 стадии тестирования приложения:
 - Сборка Docker-образов сервисов -> `build`
 - Проверки форматирования кода (ruff check, ruff format, mypy) -> `checks`
 - Запуск тестов (pytest) -> `tests` 

Для выполнения проверок для каждого из трех микросервисов используется `parallel: matrix` с указанием путей к файлам/контейнерам сервисов с помощью переменных окружения:
```
variables:
  SERVICE_PATH_FLOW_SELECTION_SERVICE: "./services/flow-selection-service"
  SERVICE_PATH_SCORING_SERVICE: "./services/scoring-service"
  SERVICE_PATH_USER_DATA_SERVICE: "./services/user-data-service"

  parallel:
    matrix:
      - IMAGE_NAME:
        - "$IMAGE_NAME_FLOW_SELECTION_SERVICE:latest"
        - "$IMAGE_NAME_SCORING_SERVICE:latest"
        - "$IMAGE_NAME_USER_DATA_SERVICE:latest"
```

Сборка Docker-образов производится только при изменении файлов сервиса:

 ```
  rules:
    - changes:
        paths:
          - "$SERVICE_PATH/**/*"
 ```

Пайплайн, запущенный при отсутствии изменений в файлах сервисов:

![alt text](docs/gitlab_ci_no_changes.png)

Пайплайн после добавления нового файла в сервис `user-data-service` - сборка произошла только для обновленного сервиса:

![alt text](docs/gitlab_ci_change_in_service.png)

Многостадийная сборка для оптимизации размеров образов - использование кэша:
```
  script:
    ...
        --export-cache type=registry,ref=$IMAGE_NAME:cache \
        --import-cache type=registry,ref=$IMAGE_NAME:cache
```

Автоматический пуш образов в GitLab registry:

```
script:
   ...
      --output type=image,name=$IMAGE_NAME,push=true
```

Запуск на push и merge request событиях - по умолчанию.


## Kubernetes
Ко всем манифестам добавлен тег:
```
  labels:
    student: belova
```

### Secrets
Созданы следующие секреты для хранения данных подключений:
  - db-credentials-belova (PostgreSQL)
  - redis-credentials-belova (Redis)
  - registry-credentials-belova (GitLab Container Registry)

Для скачивания образов в `registry-credentials-belova` записан созданный Deploy Token с правами чтения Container Registry.

### Deployments
Для управления подами сервисов созданы deployment.yaml с именами:
  - flow-selection-service-belova
  - scoring-service-belova
  - user-data-service-belova

С помощью секрета `registry-credentials-belova` осуществляется чтение и скачивание образов из Container Registry:
```
imagePullSecrets:
  - name: registry-credentials-belova
```

Переменные окружения (например для получения адреса postgres сервисом user-data-service) устанавливаются с помощью чтения секрета:
```
env: 
  - name: DB_USER
    valueFrom:
      secretKeyRef:
        name: db-credentials-belova
        key: username
  - name: DB_PASSWORD
  ...
```

Данные конфигурации `config.yaml` передаются с помощью монтирования volume:
```
  volumeMounts:
    - name: config-volume
      mountPath: app/config.yaml
      subPath: config.yaml
...
  volumes:
    - name: config-volume
      configMap:
        name: app-config-<service name>-belova
```

### ConfigMaps
Для каждого сервиса создаются файлы конфигурации с помощью ConfigMap:
  - app-config-flow-selection-service-belova
  - app-config-scoring-service-belova
  - app-config-user-data-service-belova

В качестве адреса сервиса данных используется имя и порт поднимаемого Service - `base_url: "http://user-data-service-belova:8002"`.

Адрес подключения к Redis указан следующим образом: 
```
redis:
  host: "redis-master.infra.svc.cluster.local"
  port: 6379
```

Предусмотрены префиксы для топиков Kafka и ключей Redis:
```
kafka:
  ...
  topic: "belova_scoring_results"
```

```
redis:
  ...
  key_prefix: "belova:"
```

### Services
Для каждого сервиса создается Service:
  - flow-selection-service-belova
  - scoring-service-belova
  - user-data-service-belova

С помощью k8s сервисов и переадресации портов проверяется работа приложения в браузере:
```
kubectl port-forward service/flow-selection-service-belova 8000:8000
```

```
kubectl port-forward service/scoring-service-belova 8001:8001
```

```
kubectl port-forward service/user-data-service-belova 8002:8002
```

При тестировании сервисы успешно общались между собой и с сервисами Kafka, Redis.

### Jobs
Для выполнения Alembic миграции в сервисе user-data-service создана Job'a - `user-data-service-migration-belova`.

### Запуск приложения
Команды описаны относительно `belova@workstation`, в корне которого находится папка `kubernetes` с подпапками сервисов и манифестами.

При этом существуют секреты: `db-credentials-belova`, `redis-credentials-belova`, `registry-credentials-belova`.

1. Выполнить Job миграции alembic - `kubectl apply -f kubernetes/user-data-service/job.yaml`.
2. Создать ConfigMaps сервисов:
  ```
  kubectl apply -f kubernetes/flow-selection-service/configmap.yaml
  ```
  ```
  kubectl apply -f kubernetes/scoring-service/configmap.yaml
  ```
  ```
  kubectl apply -f kubernetes/user-data-service/configmap.yaml
  ```
3. Запустить Deployments сервисов:
  ```
  kubectl apply -f kubernetes/flow-selection-service/deployment.yaml
  ```
  ```
  kubectl apply -f kubernetes/scoring-service/deployment.yaml
  ```
  ```
  kubectl apply -f kubernetes/user-data-service/deployment.yaml
  ```
4. Запустить Service сервиса данных user-data-service - `kubectl apply -f kubernetes/user-data-service/service.yaml`.

5. Опционально - запустить Services остальных сервисов:
  ```
  kubectl apply -f kubernetes/flow-selection-service/service.yaml
  ```
  ```
  kubectl apply -f kubernetes/scoring-service/service.yaml
  ```

## Helm
### Values
Для каждого из сервисов приложения созданы файлы values.yaml с дополнительными настройками сервиса:
  - данные для ConfigMap (пути и параметры для data-service, kafka, redis)
  - env переменные для подключения к БД (для user-data-service)

Указаны значения существующих переменных:
  - путь к GitLab Container Registry
  - название секрета для imagePullSecrets
  - podLabels - добавлен тег student
  - порт сервиса приложения 8000/8001/8002
  - volumes с именем ConfigMap c данными
  - volumeMount с путем сохранения config.yaml файла

### ConfigMap
Для сервисов созданы шаблоны ConfigMap, использующие значения переменных из .Values для определения данных конфигурации сервиса, например:
```
data:
  config.yaml: |
    data_service:
      base_url: "{{ .Values.dataService.host }}:{{ .Values.dataService.port }}"
```

### Service и Deployment
Шаблоны отредактированы согласно существующим k8s манифестам сервисов.

### Запуск приложения
Команды описаны относительно `belova@workstation`, в корне которого находится папка `helm-charts` с подпапками шаблонов.

При этом существуют секреты: `db-credentials-belova`, `redis-credentials-belova`, `registry-credentials-belova`.

Для запуска приложения необходимо выполнить следующие команды:
```
helm install flow-selection-service-belova ./helm-charts/flow-selection-service
```
```
helm install scoring-service-belova ./helm-charts/scoring-service
```
```
helm install user-data-service-belova ./helm-charts/user-data-service
```

### Обновление и откат версий
Проверена возможность обновления сервисов с помощью Helm:
```
belova@workstation:~/helm-charts$ helm history flow-selection-service-belova
REVISION        UPDATED                         STATUS          CHART                           APP VERSION     DESCRIPTION     
1               Thu Nov  5 17:07:50 2026        superseded      flow-selection-service-0.1.0    1.0.0           Install complete
2               Thu Nov  5 18:31:29 2026        deployed        flow-selection-service-0.1.0    1.0.0           Upgrade complete
```

## Мониторинг
Для отслеживания состояния сервисов добавлены следующие инструменты мониторинга:
  - Prometheus - сбор метрик работы сервисов
  - Grafana - графики по собранным метрикам
  - Jaeger - трейсинг запросов между сервисами приложения

### Prometheus + Grafana
В Grafana для каждого сервиса добавлен тег с его названием (`flow-selection-service`, `scoring-service`, `user-data-service`), позволяющий отображать на графиках дашборда метрики выбранных сервисов.

В основном для графиков и таблиц используются метрики сервисов, попадающие в выбранный на дашборде временной промежуток (с помощью `[$__range]`).

Конфигурация созданного дашборда сохранена в файл - `homework\config\grafana\provisioning\dashboards\Homework - Belova-1794389116590.json`.

### Jaeger traces
Для отслеживания общения сервисов между собой и между Kafka, Redis, Postgres добавлен opentelemetry трейсинг, отправляемый в сервис Jaeger.

Отслеживаются следующие сценарии работы приложения:
1. Запрос продуктов repeater/pioneer клиента
    - Запрос продуктов в `flow-selection-service`
    - Проверка/установка значения в `redis`
    - Запрос продуктов в `user-data-service`
    - Запрос продуктов в `postgres` 
    - Возвращение данных в `flow-selection-service`

Пример полученного трейса в файле - `homework\docs\traces-flow-selection-service-1794425988981.json`.

2. Скоринг и запись клиента/кредитной истории
    - Запрос создания профиля/истории в `scoring-service`
    - Отправка сообщения в `Kafka`
    - Обработка сообщения и создание профиля/истории в `user-data-service`

Пример полученного трейса в файле - `homework\docs\traces-scoring-service-1794425958877.json`.
