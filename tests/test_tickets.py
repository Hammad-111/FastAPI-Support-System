import pytest


@pytest.mark.asyncio
async def test_create_ticket(client, user_headers):
    response = await client.post(
        "/tickets",
        json={"title": "Help needed", "description": "My app is broken"},
        headers=user_headers,
    )
    assert response.status_code == 201
    data = response.json()
    assert data["title"] == "Help needed"
    assert data["status"] == "open"


@pytest.mark.asyncio
async def test_list_own_tickets(client, user_headers):
    await client.post(
        "/tickets",
        json={"title": "Ticket 1", "description": "Issue 1"},
        headers=user_headers,
    )

    response = await client.get("/tickets", headers=user_headers)
    assert response.status_code == 200
    assert len(response.json()) == 1


@pytest.mark.asyncio
async def test_agent_can_view_user_ticket(client, user_headers, agent_headers):
    create_resp = await client.post(
        "/tickets",
        json={"title": "Private", "description": "My issue"},
        headers=user_headers,
    )
    ticket_id = create_resp.json()["id"]

    response = await client.get(f"/tickets/{ticket_id}", headers=agent_headers)
    assert response.status_code == 200


@pytest.mark.asyncio
async def test_agent_reply(client, user_headers, agent_headers):
    create_resp = await client.post(
        "/tickets",
        json={"title": "Need help", "description": "Bug report"},
        headers=user_headers,
    )
    ticket_id = create_resp.json()["id"]

    response = await client.post(
        f"/tickets/{ticket_id}/replies",
        json={"message": "We are looking into it"},
        headers=agent_headers,
    )
    assert response.status_code == 200
    assert response.json()["message"] == "We are looking into it"


@pytest.mark.asyncio
async def test_user_cannot_reply(client, user_headers):
    create_resp = await client.post(
        "/tickets",
        json={"title": "Help", "description": "Issue"},
        headers=user_headers,
    )
    ticket_id = create_resp.json()["id"]

    response = await client.post(
        f"/tickets/{ticket_id}/replies",
        json={"message": "Self reply"},
        headers=user_headers,
    )
    assert response.status_code == 403


@pytest.mark.asyncio
async def test_agent_update_status(client, user_headers, agent_headers):
    create_resp = await client.post(
        "/tickets",
        json={"title": "Status test", "description": "Check status"},
        headers=user_headers,
    )
    ticket_id = create_resp.json()["id"]

    response = await client.patch(
        f"/tickets/{ticket_id}/status",
        json={"status": "in_progress"},
        headers=agent_headers,
    )
    assert response.status_code == 200
    assert response.json()["status"] == "in_progress"
