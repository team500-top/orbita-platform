#!/usr/bin/env bash
set -euo pipefail
for u in https://app.ncide.com/healthz https://app.ncide.com/api/version \
         https://office.ncide.com/healthz https://office.ncide.com/api/version \
         https://app.ncide.com/v1/open https://app.ncide.com/v1/pulse \
         https://ncide.com/orbita/ https://ncide.com/orbita-club/ https://ncide.com/pulse/; do
  code=$(curl -s -o /dev/null -w '%{http_code}' -k "$u")
  echo "$code $u"
  [ "$code" = "200" ] || exit 1
done
echo "ORBITA VERIFY OK"
