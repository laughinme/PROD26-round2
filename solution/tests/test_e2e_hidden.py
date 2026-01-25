from datetime import datetime, timedelta, timezone
from uuid import uuid4

from e2e_client import (
    API_PREFIX,
    api_request,
    api_request_raw,
    create_transaction,
    create_user_admin,
    isoformat,
    iso_now,
    login_admin,
    register_user,
    assert_api_error,
    assert_validation_error,
)


def unique_suffix() -> str:
    return uuid4().hex[:8]


def unique_base_date() -> datetime:
    seed = int(uuid4().hex[:8], 16) % 20
    return datetime.now(timezone.utc).replace(microsecond=0) - timedelta(days=2 + seed)


def test_invalid_json_returns_400():
    status, body = api_request_raw("POST", f"{API_PREFIX}/auth/login", raw_body="{bad json")
    assert status == 400
    assert_api_error(body, code="BAD_REQUEST")


def test_stats_timeseries_invalid_timezone():
    admin_token, _ = login_admin()
    now = datetime.now(timezone.utc).replace(microsecond=0)
    status, body = api_request(
        "GET",
        f"{API_PREFIX}/stats/transactions/timeseries",
        token=admin_token,
        query={
            "from": isoformat(now - timedelta(days=1)),
            "to": isoformat(now),
            "timezone": "Not/AZone",
        },
    )
    assert status == 422
    assert_validation_error(body, "timezone")


def test_stats_timeseries_hour_window_too_wide():
    admin_token, _ = login_admin()
    now = datetime.now(timezone.utc).replace(microsecond=0)
    status, body = api_request(
        "GET",
        f"{API_PREFIX}/stats/transactions/timeseries",
        token=admin_token,
        query={
            "from": isoformat(now - timedelta(days=8)),
            "to": isoformat(now),
            "groupBy": "hour",
        },
    )
    assert status == 422
    assert_api_error(body, code="VALIDATION_FAILED")


def test_stats_overview_window_too_wide():
    admin_token, _ = login_admin()
    now = datetime.now(timezone.utc).replace(microsecond=0)
    status, body = api_request(
        "GET",
        f"{API_PREFIX}/stats/overview",
        token=admin_token,
        query={"from": isoformat(now - timedelta(days=91)), "to": isoformat(now)},
    )
    assert status == 422
    assert_api_error(body, code="VALIDATION_FAILED")


def test_transactions_future_timestamp_rejected():
    admin_token, _ = login_admin()
    user = create_user_admin(admin_token, email=f"future.user.{unique_suffix()}@example.com")
    future = datetime(2999, 1, 1, tzinfo=timezone.utc)
    payload = {
        "userId": user["id"],
        "amount": 10,
        "currency": "RUB",
        "timestamp": isoformat(future),
    }
    status, body = api_request("POST", f"{API_PREFIX}/transactions", token=admin_token, json_body=payload)
    assert status == 422
    assert_api_error(body, code="VALIDATION_FAILED")


def test_transactions_list_sorted_desc():
    admin_token, _ = login_admin()
    user = create_user_admin(admin_token, email=f"sort.user.{unique_suffix()}@example.com")
    base = unique_base_date().replace(hour=12, minute=0, second=0)
    t1 = create_transaction(
        admin_token,
        {"userId": user["id"], "amount": 10, "currency": "RUB", "timestamp": isoformat(base + timedelta(minutes=1))},
    )
    t2 = create_transaction(
        admin_token,
        {"userId": user["id"], "amount": 11, "currency": "RUB", "timestamp": isoformat(base + timedelta(minutes=2))},
    )
    status, body = api_request(
        "GET",
        f"{API_PREFIX}/transactions",
        token=admin_token,
        query={"from": isoformat(base), "to": isoformat(base + timedelta(minutes=3)), "userId": user["id"]},
    )
    assert status == 200
    ids = [item["id"] for item in body["items"]]
    assert ids[:2] == [t2["transaction"]["id"], t1["transaction"]["id"]]


def test_user_cannot_get_other_transaction():
    admin_token, _ = login_admin()
    user_a = create_user_admin(admin_token, email=f"user.a.{unique_suffix()}@example.com", password="UserPass123!")
    user_b_email = f"user.b.{unique_suffix()}@example.com"
    user_b_pass = "UserPass123!"
    _, user_b = register_user(email=user_b_email, password=user_b_pass)

    tx = create_transaction(
        admin_token,
        {
            "userId": user_a["id"],
            "amount": 20,
            "currency": "RUB",
            "timestamp": iso_now(),
        },
    )

    status, body = api_request(
        "POST",
        f"{API_PREFIX}/auth/login",
        json_body={"email": user_b_email, "password": user_b_pass},
    )
    assert status == 200
    user_b_token = body["accessToken"]

    status, body = api_request("GET", f"{API_PREFIX}/transactions/{tx['transaction']['id']}", token=user_b_token)
    assert status == 403
    assert_api_error(body, code="FORBIDDEN")


def test_batch_items_limit_and_empty():
    admin_token, _ = login_admin()
    user = create_user_admin(admin_token, email=f"batch.limit.{unique_suffix()}@example.com")

    status, body = api_request(
        "POST",
        f"{API_PREFIX}/transactions/batch",
        token=admin_token,
        json_body={"items": []},
    )
    assert status == 422
    assert_api_error(body, code="VALIDATION_FAILED")

    items = [
        {
            "userId": user["id"],
            "amount": 1,
            "currency": "RUB",
            "timestamp": iso_now(),
        }
        for _ in range(501)
    ]
    status, body = api_request(
        "POST",
        f"{API_PREFIX}/transactions/batch",
        token=admin_token,
        json_body={"items": items},
    )
    assert status == 422
    assert_api_error(body, code="VALIDATION_FAILED")
