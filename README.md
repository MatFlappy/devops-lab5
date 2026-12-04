# FastAPI: тесты и CI/CD

Приложение хранит пользователей в памяти и предоставляет API `/api/v1/user`.
Сервер слушает порт `8080`, документация доступна по адресу `/docs`.
После перезапуска исходные данные восстанавливаются.

## Тесты в Python 3.12

Из корня проекта в Bash:

```bash
docker run --rm -v "$PWD:/project" -w /project python:3.12-slim \
  sh -c 'python -m pip install -r requirements-dev.txt && python -m pytest tests/ -v'
```

Пять тестов проверяют существующего и отсутствующего пользователя, создание
с уникальным email, отказ при повторном email и удаление. Fixture перед каждым
тестом создаёт новую базу, чтобы результаты не зависели от порядка запуска.
`TestClient` обращается к ASGI-приложению внутри процесса; Uvicorn для pytest
запускать не требуется.

## Docker

```bash
docker build -t flappyes/my-app:latest .
docker run --rm -p 8080:8080 flappyes/my-app:latest
```

Открыть `http://localhost:8080/docs`. Dockerfile сохраняет Python 3.11 для запуска
приложения; тестовый workflow использует Python 3.12.

## GitHub Actions

В настройках GitHub-репозитория, **Secrets and variables → Actions**, добавить:

- Repository variable `DOCKERHUB_USERNAME` со значением `flappyes`.
- Repository secret `DOCKERHUB_TOKEN` со значением access token Docker Hub,
  которому разрешена публикация в `flappyes/my-app`.

Токен хранится в GitHub Secrets. YAML содержит только ссылку на имя секрета.

`tests.yml` запускает `Test Python App` при каждом push: checkout, Python 3.12,
установка зависимостей и `python -m pytest tests/`.

`build-and-delivery.yml` запускает `Build and Delivery` после завершения тестов
в `main`. Задание выполняется только при результате `success`, получает именно
проверенный `head_sha`, входит в Docker Hub и публикует
`flappyes/my-app:latest`.

Для проверки по методичке сначала отправить изменения в `dev`, проверить тесты,
затем объединить изменения с `main` и проверить оба workflow и тег в Docker Hub.
