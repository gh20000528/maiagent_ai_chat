import pytest
from conversations.models import Conversation, Message
from conversations.tasks import generate_ai_reply

@pytest.mark.django_db
def test_generate_ai_reply_creates_assistant_message(user):
    conversation = Conversation.objects.create(
        user = user,
        status = Conversation.Status.PROCESSING,
    )

    user_message = Message.objects.create(
        conversation = conversation,
        role = 'user',
        content = 'Hello, AI!',
    )

    generate_ai_reply(user_message.id)

    assert Message.objects.filter(
        conversation = conversation,
        role ='assistant',
    ).exists()

    conversation.refresh_from_db()
    assert conversation.status == Conversation.Status.COMPLETED
    assert conversation.error_message == ''

