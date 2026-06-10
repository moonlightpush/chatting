async def register_and_get_token(client, email, nickname="User"):
    r = await client.post("/api/auth/register", json={
        "email": email, "password": "password123", "nickname": nickname
    })
    return r.json()["access_token"]


async def test_create_room(client):
    token = await register_and_get_token(client, "room1@test.com", "RoomOwner")
    r = await client.post("/api/rooms", json={"name": "Test Room", "description": "A test room"},
                          headers={"Authorization": f"Bearer {token}"})
    assert r.status_code == 201
    assert r.json()["name"] == "Test Room"
    assert r.json()["description"] == "A test room"


async def test_list_user_rooms(client):
    token = await register_and_get_token(client, "room2@test.com", "RoomUser")
    await client.post("/api/rooms", json={"name": "My Room"},
                      headers={"Authorization": f"Bearer {token}"})
    r = await client.get("/api/rooms", headers={"Authorization": f"Bearer {token}"})
    assert r.status_code == 200
    assert len(r.json()) == 1


async def test_join_and_leave_room(client):
    token_a = await register_and_get_token(client, "join_a@test.com", "JoinA")
    token_b = await register_and_get_token(client, "join_b@test.com", "JoinB")

    # A creates room
    room = await client.post("/api/rooms", json={"name": "Join Room"},
                             headers={"Authorization": f"Bearer {token_a}"})
    room_id = room.json()["id"]

    # B joins
    r = await client.post(f"/api/rooms/{room_id}/join",
                          headers={"Authorization": f"Bearer {token_b}"})
    assert r.status_code == 200

    # Check members
    members = await client.get(f"/api/rooms/{room_id}/members",
                               headers={"Authorization": f"Bearer {token_a}"})
    assert len(members.json()) == 2

    # B leaves
    r = await client.post(f"/api/rooms/{room_id}/leave",
                          headers={"Authorization": f"Bearer {token_b}"})
    assert r.status_code == 200

    members = await client.get(f"/api/rooms/{room_id}/members",
                               headers={"Authorization": f"Bearer {token_a}"})
    assert len(members.json()) == 1


async def test_search_rooms(client):
    token = await register_and_get_token(client, "search_room@test.com", "Searcher")
    await client.post("/api/rooms", json={"name": "UniqueRoomName"},
                      headers={"Authorization": f"Bearer {token}"})

    r = await client.get("/api/rooms/search?q=UniqueRoom",
                         headers={"Authorization": f"Bearer {token}"})
    assert r.status_code == 200
    assert len(r.json()) >= 1
    assert r.json()[0]["name"] == "UniqueRoomName"


async def test_update_room(client):
    token = await register_and_get_token(client, "update_room@test.com", "Updater")
    room = await client.post("/api/rooms", json={"name": "Old Name"},
                             headers={"Authorization": f"Bearer {token}"})
    room_id = room.json()["id"]

    r = await client.put(f"/api/rooms/{room_id}", json={"name": "New Name"},
                         headers={"Authorization": f"Bearer {token}"})
    assert r.status_code == 200
    assert r.json()["name"] == "New Name"


async def test_remove_member(client):
    token_a = await register_and_get_token(client, "kick_a@test.com", "KickA")
    token_b = await register_and_get_token(client, "kick_b@test.com", "KickB")

    me_b = await client.get("/api/auth/me", headers={"Authorization": f"Bearer {token_b}"})
    b_id = me_b.json()["id"]

    room = await client.post("/api/rooms", json={"name": "Kick Room"},
                             headers={"Authorization": f"Bearer {token_a}"})
    room_id = room.json()["id"]

    await client.post(f"/api/rooms/{room_id}/join",
                      headers={"Authorization": f"Bearer {token_b}"})

    # A kicks B
    r = await client.delete(f"/api/rooms/{room_id}/members/{b_id}",
                            headers={"Authorization": f"Bearer {token_a}"})
    assert r.status_code == 200

    members = await client.get(f"/api/rooms/{room_id}/members",
                               headers={"Authorization": f"Bearer {token_a}"})
    assert len(members.json()) == 1
