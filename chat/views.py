import json
import logging

import requests
from django.conf import settings
from django.http import HttpRequest, JsonResponse
from django.shortcuts import render
from django.views.decorators.http import require_GET, require_POST

from .models import ChatLog

logger = logging.getLogger(__name__)

MAX_QUERY_LEN = 4000
RECENT_LIMIT = 10


@require_GET
def index(request: HttpRequest):
    recent = ChatLog.objects.all()[:RECENT_LIMIT]
    return render(request, "chat/index.html", {"recent": recent})


@require_POST
def chat_api(request: HttpRequest) -> JsonResponse:
    try:
        payload = json.loads(request.body.decode("utf-8") or "{}")
    except json.JSONDecodeError:
        return JsonResponse({"error": "invalid JSON"}, status=400)

    query = (payload.get("query") or "").strip()
    if not query:
        return JsonResponse({"error": "query is required"}, status=400)
    if len(query) > MAX_QUERY_LEN:
        return JsonResponse(
            {"error": f"query too long (>{MAX_QUERY_LEN} chars)"}, status=400
        )

    try:
        resp = requests.post(
            settings.INFER_URL,
            json={"query": query},
            timeout=settings.INFER_TIMEOUT,
        )
        resp.raise_for_status()
        data = resp.json()
        answer = (data.get("answer") or "").strip()
        if not answer:
            raise ValueError("empty answer from inference server")
    except requests.RequestException as exc:
        logger.exception("Inference request failed")
        return JsonResponse(
            {"error": f"inference server error: {exc}"}, status=502
        )
    except (ValueError, KeyError) as exc:
        logger.exception("Invalid inference response")
        return JsonResponse(
            {"error": f"invalid inference response: {exc}"}, status=502
        )

    log = ChatLog.objects.create(query=query, answer=answer)

    return JsonResponse(
        {
            "id": log.id,
            "query": log.query,
            "answer": log.answer,
            "created_at": log.created_at.isoformat(),
        }
    )
