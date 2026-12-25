#!/usr/bin/env bash
set -euo pipefail
cd /home/deploy/orbita
# 1) Обновить код из GitHub (единственный источник истины, INFRA §34.9)
git fetch origin main && git checkout -f origin/main
# 2) Образы из GHCR по SHA из CI (на сервере НЕ строим, INFRA §4.1)
export APP_IMAGE_TAG="${APP_IMAGE_TAG:-latest}"
export OFFICE_IMAGE_TAG="${OFFICE_IMAGE_TAG:-latest}"
docker compose pull
# 3) Поднять стек без сборки на сервере
docker compose up -d --no-build --no-recreate || docker compose up -d --no-build
# 4) Один раз применить сид 1170 публикаций (идемпотентно по ON CONFLICT)
sleep 8
docker exec -i orbita-db psql -U orbita -d orbita < db/001_init.sql >/dev/null; docker exec -i orbita-db psql -U orbita -d orbita < db/002_seed.sql >/dev/null
# 5) nginx: только релиз без рестарта (INFRA §4.2)
cp nginx/app.ncide.com.conf /home/deploy/nginx/conf.d/app.ncide.com.conf
cp nginx/office.ncide.com.conf /home/deploy/nginx/conf.d/office.ncide.com.conf
docker exec nginx-service nginx -t && docker exec nginx-service nginx -s reload
echo "ORBITA DEPLOY OK"
