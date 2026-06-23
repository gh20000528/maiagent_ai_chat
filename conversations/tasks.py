from django.test import TestCase
from .models import Message
from celery import shared_task
from .models import Conversation
from ai_service.providers import get_ai_provider

import time
import logging

logger = logging.getLogger(__name__)


# 模擬一個耗時的任務, 例如呼叫第三方 AI API 來生成回覆訊息
@shared_task
def generate_ai_reply(message_id):
    logging.info(f"Generating AI reply for message ID: {message_id}")

    user_message = Message.objects.select_related('conversation').get(id=message_id)
    conversation = user_message.conversation
    
    try:
        time.sleep(3)

        provider = get_ai_provider("mock")
        fake_reply = provider.generate_reply(user_message.content)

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
