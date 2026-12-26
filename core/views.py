from uuid import uuid4

from django.core.cache import cache
from django.db import connection
from django.http import JsonResponse
from django.views.decorators.http import require_GET


@require_GET
def health(request):
    checks = {}

    try:
        with connection.cursor() as cursor:
            cursor.execute("SELECT 1")
            checks["database"] = cursor.fetchone()[0] == 1
    except Exception:
        checks["database"] = False

    key = f"healthcheck:{uuid4().hex}"

    try:
        cache.set(key, "ok", timeout=10)
        checks["redis"] = cache.get(key) == "ok"
        cache.delete(key)
    except Exception:
        checks["redis"] = False

    healthy = all(checks.values())
    responses = JsonResponse(
        {"status": "ok" if healthy else "unavailable", "checks": checks},
        status=200 if healthy else 503,
    )
    responses["Cache-Control"] = "no-store"
    return responses
