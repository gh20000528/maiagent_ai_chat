from django.shortcuts import render
from rest_framework import viewsets, status
from rest_framework.response import Response
from rest_framework.decorators import action

from .models import Conversation, Message
from .serializers import ConversationSerializer, MessageSerializer
from .tasks import generate_ai_reply

# Create your views here.


class ConversationViewSet(viewsets.ModelViewSet):
    serializer_class = ConversationSerializer

    def get_queryset(self):
        return Conversation.objects.filter(user=self.request.user).prefetch_related('messages')

    def perform_create(self, serializer):
        serializer.save(user=self.request.user)
    
    # test message "content": "Hello AI"
    @action(detail=True, methods=['post'])
    def send_message(self, request, pk=None):
        conversation = self.get_object()
        content = request.data.get('content')

        if not content:
            return Response({'detail': 'Content is required.'}, status=status.HTTP_400_BAD_REQUEST)

        conversation.status = Conversation.Status.PROCESSING
        conversation.error_message = ''
        conversation.save(update_fields=['status', 'error_message', 'update_at'])

        user_message = Message.objects.create(
            conversation=conversation,
            role='user',
            content=content
        )

        generate_ai_reply.delay(user_message.id)

        return Response(
            {
                'message': MessageSerializer(user_message).data,
                'conversation_status': conversation.status,
                'status': 'processing',
            },
            status=status.HTTP_201_CREATED
        )