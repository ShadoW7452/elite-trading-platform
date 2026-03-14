def test_token_issue_success(client, seeded_user) -> None:
    response = client.post("/api/v1/auth/token", data={"username": seeded_user.username, "password": "correct-horse-batt"}, headers={"content-type": "application/x-www-form-urlencoded"}); assert response.status_code == 200; body = response.json(); assert body["token_type"] == "bearer"; assert body["access_token"]
def test_token_issue_failure(client) -> None:
    response = client.post("/api/v1/auth/token", data={"username": "missing", "password": "wrong"}, headers={"content-type": "application/x-www-form-urlencoded"}); assert response.status_code == 401
