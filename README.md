## Docker-compose

Создан docker-compose файл, содержащий следующие сервисы:
 - Kafka Zookeeper
 - Kafka
 - Kafka UI
 - PostgreSQL
 - Redis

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
