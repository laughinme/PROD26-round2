import json
import os
from datetime import datetime, timezone
from urllib import error, parse, request
from uuid import uuid4

import pytest


BASE_URL = os.getenv("BASE_URL", "http://localhost:8080").rstrip("/")
API_PREFIX = "/api/v1"


def isoformat(dt: datetime) -> str:
    return dt.replace(microsecond=0).isoformat().replace("+00:00", "Z")


def iso_now() -> str:
    return isoformat(datetime.now(timezone.utc))


def api_request(
    method: str,
    path: str,
    *,
    token: str | None = None,
    json_body: dict | None = None,
    query: dict | None = None,
):
    url = f"{BASE_URL}{path}"
    if query:
        url = f"{url}?{parse.urlencode(query)}"

    data = None
    if json_body is not None:
        data = json.dumps(json_body).encode("utf-8")

    req = request.Request(url, data=data, method=method)
    req.add_header("Accept", "application/json")
    if json_body is not None:
        req.add_header("Content-Type", "application/json")
    if token:
        req.add_header("Authorization", f"Bearer {token}")

    try:
        with request.urlopen(req, timeout=20) as resp:
            raw_body = resp.read()
            payload = json.loads(raw_body) if raw_body else None
            return resp.status, payload
    except error.HTTPError as exc:
        raw_body = exc.read()
        payload = json.loads(raw_body) if raw_body else None
        return exc.code, payload


def api_request_raw(
    method: str,
    path: str,
    *,
    token: str | None = None,
    raw_body: str,
    content_type: str = "application/json",
):
    url = f"{BASE_URL}{path}"
    data = raw_body.encode("utf-8")

    req = request.Request(url, data=data, method=method)
    req.add_header("Accept", "application/json")
    req.add_header("Content-Type", content_type)
    if token:
        req.add_header("Authorization", f"Bearer {token}")

    try:
        with request.urlopen(req, timeout=20) as resp:
            raw_body = resp.read()
            payload = json.loads(raw_body) if raw_body else None
            return resp.status, payload
    except error.HTTPError as exc:
        raw_body = exc.read()
        payload = json.loads(raw_body) if raw_body else None
        return exc.code, payload


def login_admin() -> tuple[str, dict]:
    email = os.getenv("ADMIN_EMAIL", "admin@mail.ru")
    password = os.getenv("ADMIN_PASSWORD", "123123123aA!")
    payload = {"email": email, "password": password}
    status, body = api_request("POST", f"{API_PREFIX}/auth/login", json_body=payload)
    if status != 200:
        pytest.skip("Admin login failed; set ADMIN_EMAIL/ADMIN_PASSWORD to run admin tests")
    return body["accessToken"], body["user"]


def register_user(
    *,
    email: str | None = None,
    password: str = "Qwerty_123",
    full_name: str = "Prod User",
    region: str = "RU-MOW",
    gender: str = "MALE",
    age: int = 22,
    marital_status: str = "SINGLE",
) -> tuple[str, dict]:
    email = email or f"e2e.{uuid4().hex}@example.com"
    payload = {
        "email": email,
        "password": password,
        "fullName": full_name,
        "region": region,
        "gender": gender,
        "age": age,
        "maritalStatus": marital_status,
    }
    status, body = api_request("POST", f"{API_PREFIX}/auth/register", json_body=payload)
    assert status == 201, f"Register failed: status={status} body={body}"
    return body["accessToken"], body["user"]


def create_user_admin(
    token: str,
    *,
    email: str | None = None,
    password: str = "Qwerty_123",
    full_name: str = "Created By Admin",
    region: str = "RU-MOW",
    gender: str = "FEMALE",
    age: int = 28,
    marital_status: str = "SINGLE",
    role: str = "USER",
) -> dict:
    email = email or f"admin.{uuid4().hex}@example.com"
    payload = {
        "email": email,
        "password": password,
        "fullName": full_name,
        "region": region,
        "gender": gender,
        "age": age,
        "maritalStatus": marital_status,
        "role": role,
    }
    status, body = api_request("POST", f"{API_PREFIX}/users", token=token, json_body=payload)
    assert status == 201, f"Admin create user failed: status={status} body={body}"
    return body


def create_rule(
    token: str,
    *,
    name: str,
    dsl_expression: str,
    description: str | None = None,
    enabled: bool = True,
    priority: int = 10,
) -> dict:
    payload = {
        "name": name,
        "description": description or dsl_expression,
        "dslExpression": dsl_expression,
        "enabled": enabled,
        "priority": priority,
    }
    status, body = api_request("POST", f"{API_PREFIX}/fraud-rules", token=token, json_body=payload)
    assert status == 201, f"Create rule failed: status={status} body={body}"
    return body


def create_transaction(
    token: str,
    payload: dict,
) -> dict:
    status, body = api_request("POST", f"{API_PREFIX}/transactions", token=token, json_body=payload)
    assert status == 201, f"Create transaction failed: status={status} body={body}"
    return body


def assert_api_error(body: dict, *, code: str | None = None):
    assert isinstance(body, dict)
    if code is not None:
        assert body.get("code") == code
    for key in ("code", "message", "traceId", "timestamp", "path"):
        assert key in body


def assert_validation_error(body: dict, field: str):
    assert_api_error(body, code="VALIDATION_FAILED")
    field_errors = body.get("fieldErrors", [])
    assert isinstance(field_errors, list)
    assert any(err.get("field") == field or str(err.get("field", "")).startswith(field) for err in field_errors)
