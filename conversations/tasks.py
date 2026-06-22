from django.test import TestCase
from .models import Message
from celery import shared_task
from .models import Conversation

import time
import logging

logger = logging.getLogger(__name__)

# Create your tests here.
@shared_task
def generate_ai_reply(message_id):
    logging.info(f"Generating AI reply for message ID: {message_id}")

    user_message = Message.objects.select_related('conversation').get(id=message_id)
    conversation = user_message.conversation
    
    try:
        time.sleep(3)

        fake_reply = f"AI 回覆: 我已收到你的訊息 「{user_message.content}」"

        Message.objects.create(
            conversation = conversation,
            role = "assistant",
            content = fake_reply
        )

        conversation.status = Conversation.Status.COMPLETED
        conversation.error_message = ''
        conversation.save(update_fields=['status', 'error_message', 'update_at'])

        logger.info(
            "AI reply generated successfully. conversation_id=%s message_id=%s",
            conversation.id,
            message_id
        )

    except Exception as exc:
        conversation.status = Conversation.Status.FAILED
        conversation.error_message = str(exc)
        conversation.save(update_fields=['status', 'error_message', 'update_at'])

        logger.exception(
            "Failed to generate AI reply. conversation_id=%s message_id=%s error=%s",
            conversation.id,
            message_id,
        )

        raise
