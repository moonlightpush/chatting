async def test_register_with_email(client):
    response = await client.post("/api/auth/register", json={
        "email": "test@example.com",
        "password": "password123",
        "nickname": "TestUser",
    })
    assert response.status_code == 201
    data = response.json()
    assert "access_token" in data
    assert "refresh_token" in data
    assert data["token_type"] == "bearer"


async def test_register_missing_email_and_phone(client):
    response = await client.post("/api/auth/register", json={
        "password": "password123",
        "nickname": "TestUser",
    })
    assert response.status_code == 400


async def test_register_duplicate_email(client):
    payload = {
        "email": "dup@example.com",
        "password": "password123",
        "nickname": "User1",
    }
    await client.post("/api/auth/register", json=payload)
    response = await client.post("/api/auth/register", json={**payload, "nickname": "User2"})
    assert response.status_code == 400
    assert "already registered" in response.json()["detail"]


async def test_login_success(client):
    await client.post("/api/auth/register", json={
        "email": "login@example.com",
        "password": "password123",
        "nickname": "LoginUser",
    })
    response = await client.post("/api/auth/login", json={
        "account": "login@example.com",
        "password": "password123",
    })
    assert response.status_code == 200
    assert "access_token" in response.json()


async def test_login_wrong_password(client):
    await client.post("/api/auth/register", json={
        "email": "wrong@example.com",
        "password": "password123",
        "nickname": "WrongUser",
    })
    response = await client.post("/api/auth/login", json={
        "account": "wrong@example.com",
        "password": "wrongpassword",
    })
    assert response.status_code == 401


async def test_get_me(client):
    reg = await client.post("/api/auth/register", json={
        "email": "me@example.com",
        "password": "password123",
        "nickname": "MeUser",
    })
    token = reg.json()["access_token"]
    response = await client.get("/api/auth/me", headers={"Authorization": f"Bearer {token}"})
    assert response.status_code == 200
    data = response.json()
    assert data["email"] == "me@example.com"
    assert data["nickname"] == "MeUser"


async def test_update_profile(client):
    reg = await client.post("/api/auth/register", json={
        "email": "profile@example.com",
        "password": "password123",
        "nickname": "OldName",
    })
    token = reg.json()["access_token"]
    response = await client.put(
        "/api/auth/profile",
        json={"nickname": "NewName", "signature": "Hello!"},
        headers={"Authorization": f"Bearer {token}"},
    )
    assert response.status_code == 200
    assert response.json()["nickname"] == "NewName"
    assert response.json()["signature"] == "Hello!"


async def test_me_unauthorized(client):
    response = await client.get("/api/auth/me")
    assert response.status_code == 403
