# Orbita Platform (Venture Planet / Орбита)

Публичные сервисы: **https://app.ncide.com** (OPEN, CLUB, TRACKING, витрина «Пульс», питчинг).
Внутренние сервисы автоматизации и дашборд: **https://office.ncide.com**.
Лендинги: **https://ncide.com/<свободный-slug>** в стилистике ncide.com.

INFRA-v9: микросервисная архитектура (§40), один `nginx-service` на US2 (§4.2),
`conf.d/<домен>.conf` + `set $upstream` (§4.5), TLS certbot, DNS pdnsutil (§24),
GitHub — единственный источник истины (§34.9), образы собираются в CI и публикуются в GHCR,
на сервере только `docker compose up -d --no-build` (§4.1).

## Сервисы
| Контейнер | Роль | Порт |
|---|---|---|
| orbita-app-gateway | публичный gateway, rate-limit, маршрутизация /v1/ | 4095 |
| orbita-app-api | OPEN / CLUB / TRACKING / ПУЛЬС / ПИТЧИНГ | expose 8000 |
| orbita-app-web | SPA публичных сервисов | expose 80 |
| orbita-office-gateway | внутренний gateway + дашборд, X-Internal-Token | 4098 |
| orbita-office-api | 25 сервисов автоматизации, OKR/KPI, календарь, контент | expose 8001 |
| orbita-office-worker | планировщик публикаций и очередей | expose 8002 |
| orbita-db | PostgreSQL 16 (своя логическая БД orbita) | internal |
| orbita-redis | Redis 7 (кэш, rate-limit, очереди) | internal |

## Переменные окружения
См. `.env.example`. Секреты — только в Vaultwarden (`NCIDE_API_KEY`, `INTERNAL_TOKEN`, `TELEGRAM_BOT_TOKEN`).

## Переиспользование Ярус-1 рантайма (INFRA §40.6)
Образ `ghcr.io/berriai/litellm:main-stable` уже содержит `fastapi`, `uvicorn`, `httpx`, `psycopg` (v3) и используется как общий рантайм для Python-сервисов Орбиты через bind-mount кода из GitHub. На US2 не выполняется `docker compose build` (INFRA §4.1): деплой — `docker compose up -d --no-build`.
