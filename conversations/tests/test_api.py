import pytest
from rest_framework.test import APIClient
from conversations.models import Conversation, Message
from unittest.mock import patch

@pytest.mark.django_db
def test_create_conversation_and_message(user):
    client = APIClient()
    client.force_authenticate(user=user)

    response = client.post('/api/conversations/')

    assert response.status_code == 201
    assert Conversation.objects.count() == 1
    assert Conversation.objects.first().user == user


@pytest.mark.django_db
def test_send_message_creates_user_message(user):
    with patch("conversations.views.generate_ai_reply.delay") as mock_task:
        conversation = Conversation.objects.create(user=user)

        client = APIClient()
        client.force_authenticate(user=user)

        response = client.post(
            f"/api/conversations/{conversation.id}/send_message/",
            {"content": "Hello AI"},
            format="json",
        )

        assert response.status_code == 201

        assert Message.objects.filter(
            conversation=conversation,
            role="user",
            content="Hello AI",
        ).exists()

        conversation.refresh_from_db()
        assert conversation.status == Conversation.Status.PROCESSING

        mock_task.assert_called_once()

@pytest.mark.django_db
def test_conversation_list_only_returns_user_conversations(user, django_user_model):
    other_user = django_user_model.objects.create_user(
        username = 'otheruser',
        email = 'otheruser@example.com',
        password = 'password123',
    )

    own_conversation = Conversation.objects.create(user=user)
    Conversation.objects.create(user=other_user)

    client = APIClient()
    client.force_authenticate(user=user)

    response = client.get('/api/conversations/')

    assert response.status_code == 200
    assert len(response.data) == 1
    assert response.data[0]['id'] == own_conversation.id


@pytest.mark.django_db
def test_search_conversations_by_message_content(user):
    client = APIClient()
    client.force_authenticate(user=user)

    matched_conversation = Conversation.objects.create(user=user)
    Message.objects.create(
        conversation = matched_conversation,
        role = 'user',
        content = 'Hello AI'
    )

    unmatched_conversation = Conversation.objects.create(user=user)
    Message.objects.create(
        conversation = unmatched_conversation,
        role = 'user',
        content = 'banana only'
    )

    response = client.get("/api/conversations/?search=Hello")

    assert response.status_code == 200
    assert len(response.data) == 1
    assert response.data[0]["id"] == matched_conversation.id
    