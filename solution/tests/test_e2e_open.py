from datetime import datetime, timedelta, timezone
from uuid import uuid4

from e2e_client import (
    API_PREFIX,
    api_request,
    create_rule,
    create_transaction,
    create_user_admin,
    isoformat,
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


def test_open_ping():
    status, body = api_request("GET", f"{API_PREFIX}/ping")
    assert status == 200
    assert body == {"status": "ok"}


def test_open_users_flow():
    admin_token, admin_user = login_admin()

    user_email = f"user.{unique_suffix()}@example.com"
    password = "Qwerty_123"
    user_token, user = register_user(email=user_email, password=password)
    user_id = user["id"]

    status, body = api_request(
        "POST",
        f"{API_PREFIX}/auth/login",
        json_body={"email": user_email, "password": password},
    )
    assert status == 200
    assert body["user"]["id"] == user_id

    status, body = api_request(
        "POST",
        f"{API_PREFIX}/auth/login",
        json_body={"email": user_email, "password": "asdasdasdasdas123!"},
    )
    assert status == 401
    assert_api_error(body, code="UNAUTHORIZED")

    status, body = api_request("GET", f"{API_PREFIX}/users/me", token=user_token)
    assert status == 200
    assert body["id"] == user_id

    status, body = api_request(
        "PUT",
        f"{API_PREFIX}/users/me",
        token=user_token,
        json_body={
            "fullName": "Updated User",
            "age": 23,
            "region": "RU-SPB",
            "gender": None,
            "maritalStatus": "MARRIED",
        },
    )
    assert status == 200
    assert body["fullName"] == "Updated User"

    status, body = api_request(
        "PUT",
        f"{API_PREFIX}/users/{user_id}",
        token=user_token,
        json_body={
            "fullName": "SelfUpdated User",
            "age": 24,
            "region": "RU-MOW",
            "gender": "MALE",
            "maritalStatus": None,
        },
    )
    assert status == 200
    assert body["fullName"] == "SelfUpdated User"

    status, body = api_request(
        "PUT",
        f"{API_PREFIX}/users/{user_id}",
        token=admin_token,
        json_body={
            "fullName": "Updated ByAdmin",
            "age": 24,
            "region": "RU-MOW",
            "gender": "MALE",
            "maritalStatus": None,
            "role": "USER",
            "isActive": True,
        },
    )
    assert status == 200
    assert body["fullName"] == "Updated ByAdmin"

    status, body = api_request("GET", f"{API_PREFIX}/users/{user_id}", token=user_token)
    assert status == 200
    assert body["id"] == user_id

    status, body = api_request("GET", f"{API_PREFIX}/users/{admin_user['id']}", token=user_token)
    assert status == 403
    assert_api_error(body, code="FORBIDDEN")

    status, body = api_request("GET", f"{API_PREFIX}/users", token=admin_token, query={"page": 0, "size": 10})
    assert status == 200
    ids = {item["id"] for item in body["items"]}
    assert admin_user["id"] in ids
    assert user_id in ids

    status, body = api_request("GET", f"{API_PREFIX}/users", token=user_token)
    assert status == 403
    assert_api_error(body, code="FORBIDDEN")

    created_user = create_user_admin(
        admin_token,
        email=f"created.by.admin.{unique_suffix()}@example.com",
        full_name="Created By Admin",
        gender="FEMALE",
        age=28,
    )

    status, body = api_request("GET", f"{API_PREFIX}/users/{created_user['id']}", token=admin_token)
    assert status == 200
    assert body["email"] == created_user["email"]

    status, body = api_request("DELETE", f"{API_PREFIX}/users/{created_user['id']}", token=admin_token)
    assert status == 204
    assert body is None

    status, body = api_request("DELETE", f"{API_PREFIX}/users/{created_user['id']}", token=admin_token)
    assert status == 204
    assert body is None

    status, body = api_request("GET", f"{API_PREFIX}/users/{created_user['id']}", token=admin_token)
    assert status == 200
    assert body["isActive"] is False


def test_open_fraud_flow():
    admin_token, _ = login_admin()

    suffix = unique_suffix()
    rule_high = create_rule(
        admin_token,
        name=f"High amount {suffix}",
        dsl_expression="amount > 10000",
        priority=10,
    )
    rule_rub = create_rule(
        admin_token,
        name=f"RUB only {suffix}",
        dsl_expression="currency = 'RUB'",
        priority=20,
    )

    status, body = api_request(
        "POST",
        f"{API_PREFIX}/fraud-rules",
        token=admin_token,
        json_body={
            "name": rule_high["name"],
            "description": rule_high["description"],
            "dslExpression": rule_high["dslExpression"],
            "enabled": True,
            "priority": 10,
        },
    )
    assert status == 409
    assert_api_error(body, code="RULE_NAME_ALREADY_EXISTS")

    status, body = api_request("GET", f"{API_PREFIX}/fraud-rules", token=admin_token)
    assert status == 200
    ids = {item["id"] for item in body}
    assert rule_high["id"] in ids
    assert rule_rub["id"] in ids

    status, body = api_request("GET", f"{API_PREFIX}/fraud-rules/{rule_high['id']}", token=admin_token)
    assert status == 200
    assert body["id"] == rule_high["id"]

    status, body = api_request(
        "PUT",
        f"{API_PREFIX}/fraud-rules/{rule_high['id']}",
        token=admin_token,
        json_body={
            "name": rule_high["name"],
            "description": rule_high["description"],
            "dslExpression": rule_high["dslExpression"],
            "enabled": True,
            "priority": 1,
        },
    )
    assert status == 200
    assert body["priority"] == 1

    status, body = api_request(
        "POST",
        f"{API_PREFIX}/fraud-rules/validate",
        token=admin_token,
        json_body={"dslExpression": "((amount = 5) and user.region   = '123')  OR (amount = 10)"},
    )
    assert status == 200
    assert body["isValid"] is True
    assert body["normalizedExpression"] == "amount = 5 AND user.region = '123' OR amount = 10"
    assert body["errors"] == []

    status, body = api_request("DELETE", f"{API_PREFIX}/fraud-rules/{rule_rub['id']}", token=admin_token)
    assert status == 204

    status, body = api_request("DELETE", f"{API_PREFIX}/fraud-rules/{rule_high['id']}", token=admin_token)
    assert status == 204

    status, body = api_request("GET", f"{API_PREFIX}/fraud-rules/{rule_rub['id']}", token=admin_token)
    assert status == 200
    assert body["enabled"] is False


def test_open_transactions_flow():
    admin_token, _ = login_admin()

    user_main = create_user_admin(
        admin_token,
        email=f"transaction.user.{unique_suffix()}@example.com",
        full_name="Transaction Test User",
        gender="MALE",
        age=30,
        region="Moscow",
        password="TestPass123!",
    )
    user_old = create_user_admin(
        admin_token,
        email=f"transaction.user2.{unique_suffix()}@example.com",
        full_name="Transaction Test User",
        gender="MALE",
        age=91,
        region="Moscow",
        password="TestPass123!",
    )

    suffix = unique_suffix()
    rule_high = create_rule(
        admin_token,
        name=f"High amount check {suffix}",
        dsl_expression="amount > 10000",
        description="Block transactions over 10000",
        priority=10,
    )
    rule_old = create_rule(
        admin_token,
        name=f"Old humans risk {suffix}",
        dsl_expression="user.age > 90",
        description="Block transactions with users older than 90",
        priority=11,
    )

    base = unique_base_date().replace(hour=10, minute=0, second=0)
    ts1 = base + timedelta(minutes=1)
    ts2 = base + timedelta(minutes=5)
    ts3 = base + timedelta(minutes=6)

    t1 = create_transaction(
        admin_token,
        {
            "userId": user_main["id"],
            "amount": 1999.99,
            "currency": "RUB",
            "merchantId": "shop-123",
            "merchantCategoryCode": "5411",
            "timestamp": isoformat(ts1),
            "ipAddress": "192.168.0.1",
            "deviceId": "device-abc",
            "channel": "WEB",
            "location": {"country": "RU", "city": "Moscow", "latitude": 55.7558, "longitude": 37.6173},
            "metadata": {"cartSize": 3},
        },
    )
    assert t1["transaction"]["status"] == "APPROVED"
    assert t1["transaction"]["isFraud"] is False

    t2 = create_transaction(
        admin_token,
        {
            "userId": user_main["id"],
            "amount": 15000,
            "currency": "RUB",
            "merchantId": "shop-999",
            "merchantCategoryCode": "7995",
            "timestamp": isoformat(ts2),
            "ipAddress": "10.0.0.7",
            "deviceId": "device-xyz",
            "channel": "MOBILE",
            "location": {"country": "RU", "city": "Moscow"},
        },
    )
    assert t2["transaction"]["status"] == "DECLINED"
    assert t2["transaction"]["isFraud"] is True

    t3 = create_transaction(
        admin_token,
        {
            "userId": user_old["id"],
            "amount": 90,
            "currency": "RUB",
            "merchantId": "shop-999",
            "merchantCategoryCode": "7995",
            "timestamp": isoformat(ts3),
            "ipAddress": "10.0.0.7",
            "deviceId": "device-xyz",
            "channel": "MOBILE",
            "location": {"country": "RU", "city": "Moscow"},
        },
    )
    assert t3["transaction"]["status"] == "DECLINED"
    assert t3["transaction"]["isFraud"] is True

    results_map = {}
    for payload in (t1, t2, t3):
        results = payload["ruleResults"]
        assert results
        mapped = {item["ruleId"]: item for item in results}
        assert rule_high["id"] in mapped
        assert rule_old["id"] in mapped
        order = [item["ruleId"] for item in results]
        assert order.index(rule_high["id"]) < order.index(rule_old["id"])
        assert mapped[rule_high["id"]]["description"]
        assert mapped[rule_old["id"]]["description"]
        results_map[payload["transaction"]["id"]] = mapped

    assert results_map[t1["transaction"]["id"]][rule_high["id"]]["matched"] is False
    assert results_map[t1["transaction"]["id"]][rule_old["id"]]["matched"] is False
    assert results_map[t2["transaction"]["id"]][rule_high["id"]]["matched"] is True
    assert results_map[t2["transaction"]["id"]][rule_old["id"]]["matched"] is False
    assert results_map[t3["transaction"]["id"]][rule_high["id"]]["matched"] is False
    assert results_map[t3["transaction"]["id"]][rule_old["id"]]["matched"] is True

    status, body = api_request("GET", f"{API_PREFIX}/transactions/{t1['transaction']['id']}", token=admin_token)
    assert status == 200
    assert body["transaction"]["id"] == t1["transaction"]["id"]

    status, body = api_request("GET", f"{API_PREFIX}/transactions/{t2['transaction']['id']}", token=admin_token)
    assert status == 200
    assert body["transaction"]["id"] == t2["transaction"]["id"]

    from_ts = base - timedelta(minutes=1)
    to_ts = base + timedelta(minutes=10)
    status, body = api_request(
        "GET",
        f"{API_PREFIX}/transactions",
        token=admin_token,
        query={"from": isoformat(from_ts), "to": isoformat(to_ts), "page": 0, "size": 20},
    )
    assert status == 200
    ids = [item["id"] for item in body["items"]]
    assert ids[:3] == [t3["transaction"]["id"], t2["transaction"]["id"], t1["transaction"]["id"]]

    status, body = api_request(
        "GET",
        f"{API_PREFIX}/transactions",
        token=admin_token,
        query={"from": isoformat(from_ts), "to": isoformat(to_ts), "userId": user_main["id"]},
    )
    assert status == 200
    assert body["total"] == 2
    assert all(item["userId"] == user_main["id"] for item in body["items"])

    status, body = api_request(
        "GET",
        f"{API_PREFIX}/transactions",
        token=admin_token,
        query={"from": isoformat(from_ts), "to": isoformat(to_ts), "status": "APPROVED"},
    )
    assert status == 200
    assert body["total"] == 1
    assert body["items"][0]["id"] == t1["transaction"]["id"]

    status, body = api_request(
        "GET",
        f"{API_PREFIX}/transactions",
        token=admin_token,
        query={"from": isoformat(from_ts), "to": isoformat(to_ts), "isFraud": "true"},
    )
    assert status == 200
    ids = {item["id"] for item in body["items"]}
    assert {t2["transaction"]["id"], t3["transaction"]["id"]}.issubset(ids)


def test_open_transactions_validation_errors():
    admin_token, _ = login_admin()
    user = create_user_admin(admin_token, email=f"tx.valid.{unique_suffix()}@example.com")
    base = unique_base_date().replace(hour=10, minute=0, second=0)

    base_payload = {
        "userId": user["id"],
        "amount": 100,
        "currency": "RUB",
        "timestamp": isoformat(base),
    }

    cases = [
        ("negative_amount", {"amount": -100}, "amount"),
        ("zero_amount", {"amount": 0}, "amount"),
        ("invalid_currency", {"currency": "INVALID"}, "currency"),
        ("too_large", {"amount": 1000000000}, "amount"),
        ("currency_format", {"currency": "ru"}, "currency"),
        ("lat_only", {"location": {"latitude": 55.7558}}, "location"),
        ("lon_only", {"location": {"longitude": 37.6173}}, "location"),
        ("bad_country", {"location": {"country": "rus"}}, "location.country"),
        ("bad_lat", {"location": {"latitude": 100, "longitude": 37.6173}}, "location.latitude"),
        ("bad_lon", {"location": {"latitude": 55.7558, "longitude": 200}}, "location.longitude"),
    ]

    for name, overrides, field in cases:
        payload = dict(base_payload)
        payload.update(overrides)
        status, body = api_request("POST", f"{API_PREFIX}/transactions", token=admin_token, json_body=payload)
        assert status == 422, f"{name} should be 422"
        assert_validation_error(body, field)

    for name, drop_key, field in (
        ("missing_amount", "amount", "amount"),
        ("missing_timestamp", "timestamp", "timestamp"),
        ("missing_currency", "currency", "currency"),
    ):
        payload = dict(base_payload)
        payload.pop(drop_key)
        status, body = api_request("POST", f"{API_PREFIX}/transactions", token=admin_token, json_body=payload)
        assert status == 422, f"{name} should be 422"
        assert_validation_error(body, field)

    payload = dict(base_payload)
    payload["userId"] = "00000000-0000-0000-0000-000000000000"
    status, body = api_request("POST", f"{API_PREFIX}/transactions", token=admin_token, json_body=payload)
    assert status == 404
    assert_api_error(body, code="NOT_FOUND")
    assert body.get("details", {}).get("userId") == payload["userId"]


def test_open_transactions_batch():
    admin_token, _ = login_admin()
    user = create_user_admin(admin_token, email=f"batch.user.{unique_suffix()}@example.com")

    base = unique_base_date().replace(hour=11, minute=0, second=0)
    payload = {
        "items": [
            {"userId": user["id"], "amount": 500, "currency": "RUB", "timestamp": isoformat(base)},
            {"userId": user["id"], "amount": 750.5, "currency": "RUB", "timestamp": isoformat(base + timedelta(minutes=1))},
            {"userId": user["id"], "amount": 1200, "currency": "USD", "timestamp": isoformat(base + timedelta(minutes=2))},
        ]
    }
    status, body = api_request("POST", f"{API_PREFIX}/transactions/batch", token=admin_token, json_body=payload)
    assert status == 201
    assert len(body["items"]) == 3
    assert all(item.get("decision") for item in body["items"])

    payload = {
        "items": [
            {"userId": user["id"], "amount": 300, "currency": "RUB", "timestamp": isoformat(base + timedelta(minutes=10))},
            {"userId": user["id"], "amount": -100, "currency": "RUB", "timestamp": isoformat(base + timedelta(minutes=11))},
            {"userId": user["id"], "amount": 200, "currency": "RUB", "timestamp": isoformat(base + timedelta(minutes=12))},
        ]
    }
    status, body = api_request("POST", f"{API_PREFIX}/transactions/batch", token=admin_token, json_body=payload)
    assert status == 207
    assert body["items"][1]["error"]["code"] == "VALIDATION_FAILED"
    assert body["items"][1]["error"]["details"]["fieldErrors"][0]["field"] == "amount"

    payload = {
        "items": [
            {"userId": user["id"], "amount": 100, "currency": "RUB", "timestamp": isoformat(base + timedelta(minutes=20))},
            {"userId": "00000000-0000-0000-0000-000000000000", "amount": 100, "currency": "RUB", "timestamp": isoformat(base + timedelta(minutes=21))},
            {"userId": user["id"], "amount": 100, "currency": "RUB", "timestamp": isoformat(base + timedelta(minutes=22))},
        ]
    }
    status, body = api_request("POST", f"{API_PREFIX}/transactions/batch", token=admin_token, json_body=payload)
    assert status == 207
    assert body["items"][1]["error"]["code"] == "NOT_FOUND"
    success_id = body["items"][0]["decision"]["transaction"]["id"]

    status, body = api_request("GET", f"{API_PREFIX}/transactions/{success_id}", token=admin_token)
    assert status == 200
    assert body["transaction"]["id"] == success_id


def test_open_stats_flow():
    admin_token, _ = login_admin()

    suffix = unique_suffix()
    rule_high = create_rule(
        admin_token,
        name=f"High amount {suffix}",
        dsl_expression="amount > 10000",
        priority=10,
    )
    rule_rub = create_rule(
        admin_token,
        name=f"RUB only {suffix}",
        dsl_expression="currency != 'RUB'",
        priority=20,
    )

    user = create_user_admin(
        admin_token,
        email=f"stats.user.{unique_suffix()}@example.com",
        full_name="Stats User",
        gender="MALE",
        age=25,
        region="Moscow",
        password="Test12345!",
    )

    now = datetime.now(timezone.utc).replace(minute=0, second=0, microsecond=0)
    offset_days = 2 + (int(uuid4().hex[:8], 16) % 20)
    base = now - timedelta(days=offset_days)
    ts1 = base + timedelta(hours=1)
    ts2 = base + timedelta(hours=2)
    ts3 = base + timedelta(hours=3)

    create_transaction(
        admin_token,
        {
            "userId": user["id"],
            "amount": 1000,
            "currency": "RUB",
            "merchantId": "shop-ok",
            "deviceId": "dev-0-1",
            "ipAddress": "10.0.0.1",
            "location": {"city": "Moscow"},
            "timestamp": isoformat(ts1),
        },
    )
    create_transaction(
        admin_token,
        {
            "userId": user["id"],
            "amount": 20000,
            "currency": "RUB",
            "merchantId": "shop-risk",
            "deviceId": "dev-0-2",
            "ipAddress": "10.0.0.2",
            "location": {"city": "Moscow"},
            "timestamp": isoformat(ts2),
        },
    )
    create_transaction(
        admin_token,
        {
            "userId": user["id"],
            "amount": 500,
            "currency": "USD",
            "merchantId": "shop-risk",
            "deviceId": "dev-3",
            "ipAddress": "10.0.0.3",
            "location": {"city": "Berlin"},
            "timestamp": isoformat(ts3),
        },
    )

    from_ts = base
    to_ts = base + timedelta(hours=4)

    status, body = api_request(
        "GET",
        f"{API_PREFIX}/stats/overview",
        token=admin_token,
        query={"from": isoformat(from_ts), "to": isoformat(to_ts)},
    )
    assert status == 200
    assert body["volume"] == 3
    assert body["gmv"] == 21500
    assert body["approvalRate"] == 0.33
    assert body["declineRate"] == 0.67
    assert body["topRiskMerchants"][0]["merchantId"] == "shop-risk"
    assert body["topRiskMerchants"][0]["txCount"] == 2
    assert body["topRiskMerchants"][0]["declineRate"] == 1.0

    status, body = api_request(
        "GET",
        f"{API_PREFIX}/stats/transactions/timeseries",
        token=admin_token,
        query={
            "from": isoformat(from_ts),
            "to": isoformat(to_ts),
            "groupBy": "day",
        },
    )
    assert status == 200
    assert len(body["points"]) == 1
    point = body["points"][0]
    assert point["txCount"] == 3
    assert point["gmv"] == 21500
    assert point["approvalRate"] == 0.33
    assert point["declineRate"] == 0.67

    status, body = api_request(
        "GET",
        f"{API_PREFIX}/stats/rules/matches",
        token=admin_token,
        query={"from": isoformat(from_ts), "to": isoformat(to_ts)},
    )
    assert status == 200
    by_name = {item["ruleName"]: item for item in body["items"]}
    assert by_name[rule_high["name"]]["matches"] == 1
    assert by_name[rule_high["name"]]["shareOfDeclines"] == 0.5
    assert by_name[rule_rub["name"]]["matches"] == 1
    assert by_name[rule_rub["name"]]["shareOfDeclines"] == 0.5

    status, body = api_request(
        "GET",
        f"{API_PREFIX}/stats/merchants/risk",
        token=admin_token,
        query={"from": isoformat(from_ts), "to": isoformat(to_ts)},
    )
    assert status == 200
    assert body["items"][0]["merchantId"] == "shop-risk"
    assert body["items"][0]["declineRate"] == 1.0

    status, body = api_request(
        "GET",
        f"{API_PREFIX}/stats/users/{user['id']}/risk-profile",
        token=admin_token,
    )
    assert status == 200
    assert body["txCount_24h"] == 0
    assert body["gmv_24h"] == 0
    assert body["distinctDevices_24h"] == 0
    assert body["distinctIps_24h"] == 0
    assert body["distinctCities_24h"] == 0
    assert body["declineRate_30d"] == 0.67
    assert body["lastSeenAt"] == isoformat(ts3)


def test_open_stats_user_risk_profile_last_seen():
    admin_token, _ = login_admin()

    user = create_user_admin(
        admin_token,
        email=f"stats.lastseen.{unique_suffix()}@example.com",
        full_name="Stats User",
        gender="MALE",
        age=25,
        region="Moscow",
        password="Test12345!",
    )

    future = datetime.now(timezone.utc).replace(second=0, microsecond=0) + timedelta(minutes=2)
    create_transaction(
        admin_token,
        {
            "userId": user["id"],
            "amount": 1000,
            "currency": "RUB",
            "merchantId": "shop-ok",
            "timestamp": isoformat(future),
        },
    )

    status, body = api_request(
        "GET",
        f"{API_PREFIX}/stats/users/{user['id']}/risk-profile",
        token=admin_token,
    )
    assert status == 200
    assert body["txCount_24h"] == 1
    assert body["gmv_24h"] == 1000
    assert body["lastSeenAt"] == isoformat(future)
