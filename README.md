# Product Discovery Platform (ЛР № 3)

Базовая реализация распределённой системы управления продуктовыми гипотезами и исследованиями на базе архитектуры из ЛР № 1 и ЛР № 2.

## Структура проекта

- **gateway/** — внешний слой GraphQL API (**FastAPI** + **Strawberry GraphQL**):
  - **config.py** — конфигурация шлюза;
  - **types.py** — GraphQL **type**, **enum**, **input**;
  - **resolvers.py** — тонкие резолверы (без бизнес-логики);
  - **schema.py** — корневая схема **Query**;
  - **clients/interfaces.py** — абстрактные интерфейсы клиентов сервисов;
  - **clients/http.py** — вызовы внутренних приложений по HTTP/JSON; **clients/mocks.py** — адаптеры сервисного слоя и фабрика для тестов.
- **services/** — 12 изолированных микросервисов (**hypothesis_service**, **research_service**, **report_service**, **roadmap_service**, **analytics_service**, **product_service**, **user_service**, **notification_service**, **idea_portal_service**, **file_storage_service**, **audit_service**, **integration_service**), каждый со своей БД SQLite и слоями **config.py**, **models.py**, **repository.py**, **service.py**, **seed.py**.
- **shared/** — общие исключения (**EntityNotFoundError**, **ValidationError**) и помощник подключения к SQLite.
- **tests/** — модульные и интеграционные тесты сервисов и GraphQL API.

## Запуск

```bash
cd product_discovery_platform
python -m pip install -r requirements.txt
python -m pytest -v
python run_platform.py
```

Сценарий запуска поднимает 12 сервисов и шлюз в отдельных процессах. GraphiQL доступен по адресу http://127.0.0.1:8000/graphql. У каждого приложения есть маршрут /health.

Для раздельного запуска выполните `python -m services.runtime <имя>` для каждого сервиса и `python -m uvicorn gateway.app:app` для шлюза. Имена и порты перечислены в `shared/endpoints.py`. Например, `python -m services.runtime hypothesis` запускает только Hypothesis Service на порту 8004. Переменная `PDP_HYPOTHESIS_PORT` меняет порт, а `PDP_HYPOTHESIS_URL` задаёт адрес, используемый шлюзом. `PDP_DATA_DIR` указывает каталог для файлов SQLite.

Пример запроса к начальному набору данных:

```graphql
{
  hypotheses(filter: {productId: "prod-001", priority: P1}) { id }
  researches(filter: {status: REPORT_READY}) { id design { id } reports { id } }
  roadmap(productId: "prod-001", quarter: "2026-Q4") { id }
  ideas(productId: "prod-003") { id productId }
  activityLogs(productId: "prod-001") { id }
}
```
