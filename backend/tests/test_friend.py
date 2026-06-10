async def register_and_get_token(client, email, nickname="User"):
    r = await client.post("/api/auth/register", json={
        "email": email, "password": "password123", "nickname": nickname
    })
    return r.json()["access_token"]


async def test_search_users(client):
    token_a = await register_and_get_token(client, "a@test.com", "Alice")
    await register_and_get_token(client, "b@test.com", "Bob")

    r = await client.get("/api/friends/search?q=Bob", headers={"Authorization": f"Bearer {token_a}"})
    assert r.status_code == 200
    assert len(r.json()) == 1
    assert r.json()[0]["nickname"] == "Bob"


async def test_search_excludes_self(client):
    token_a = await register_and_get_token(client, "self@test.com", "SelfUser")

    r = await client.get("/api/friends/search?q=SelfUser", headers={"Authorization": f"Bearer {token_a}"})
    assert r.status_code == 200
    assert len(r.json()) == 0


async def test_send_friend_request(client):
    token_a = await register_and_get_token(client, "req_a@test.com", "ReqA")
    token_b = await register_and_get_token(client, "req_b@test.com", "ReqB")

    # Get B's user id
    me_b = await client.get("/api/auth/me", headers={"Authorization": f"Bearer {token_b}"})
    b_id = me_b.json()["id"]

    r = await client.post("/api/friends/request", json={"to_user_id": b_id},
                          headers={"Authorization": f"Bearer {token_a}"})
    assert r.status_code == 201
    assert r.json()["status"] == "pending"


async def test_accept_friend_request(client):
    token_a = await register_and_get_token(client, "acc_a@test.com", "AccA")
    token_b = await register_and_get_token(client, "acc_b@test.com", "AccB")

    me_b = await client.get("/api/auth/me", headers={"Authorization": f"Bearer {token_b}"})
    b_id = me_b.json()["id"]

    # A sends request to B
    await client.post("/api/friends/request", json={"to_user_id": b_id},
                      headers={"Authorization": f"Bearer {token_a}"})

    # B sees pending request
    reqs = await client.get("/api/friends/requests", headers={"Authorization": f"Bearer {token_b}"})
    assert len(reqs.json()) == 1
    req_id = reqs.json()[0]["id"]

    # B accepts
    r = await client.put(f"/api/friends/request/{req_id}/accept",
                         headers={"Authorization": f"Bearer {token_b}"})
    assert r.status_code == 200
    assert r.json()["status"] == "accepted"

    # Both are now friends
    friends_a = await client.get("/api/friends", headers={"Authorization": f"Bearer {token_a}"})
    friends_b = await client.get("/api/friends", headers={"Authorization": f"Bearer {token_b}"})
    assert len(friends_a.json()) == 1
    assert len(friends_b.json()) == 1


async def test_reject_friend_request(client):
    token_a = await register_and_get_token(client, "rej_a@test.com", "RejA")
    token_b = await register_and_get_token(client, "rej_b@test.com", "RejB")

    me_b = await client.get("/api/auth/me", headers={"Authorization": f"Bearer {token_b}"})
    b_id = me_b.json()["id"]

    await client.post("/api/friends/request", json={"to_user_id": b_id},
                      headers={"Authorization": f"Bearer {token_a}"})

    reqs = await client.get("/api/friends/requests", headers={"Authorization": f"Bearer {token_b}"})
    req_id = reqs.json()[0]["id"]

    r = await client.put(f"/api/friends/request/{req_id}/reject",
                         headers={"Authorization": f"Bearer {token_b}"})
    assert r.status_code == 200
    assert r.json()["status"] == "rejected"

    # Not friends
    friends_a = await client.get("/api/friends", headers={"Authorization": f"Bearer {token_a}"})
    assert len(friends_a.json()) == 0


async def test_duplicate_friend_request(client):
    token_a = await register_and_get_token(client, "dup_a@test.com", "DupA")
    token_b = await register_and_get_token(client, "dup_b@test.com", "DupB")

    me_b = await client.get("/api/auth/me", headers={"Authorization": f"Bearer {token_b}"})
    b_id = me_b.json()["id"]

    await client.post("/api/friends/request", json={"to_user_id": b_id},
                      headers={"Authorization": f"Bearer {token_a}"})
    r = await client.post("/api/friends/request", json={"to_user_id": b_id},
                          headers={"Authorization": f"Bearer {token_a}"})
    assert r.status_code == 400
    assert "already sent" in r.json()["detail"]
