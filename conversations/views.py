from rest_framework import viewsets, status
from rest_framework.response import Response
from rest_framework.decorators import action

from .models import Conversation, Message
from .serializers import ConversationSerializer, MessageSerializer
from .tasks import generate_ai_reply

# Create your views here.


class ConversationViewSet(viewsets.ModelViewSet):
    """
    Main workflow:
    1. Create or retrieve a conversation.
    2. Save the user's message.
    3. Mark the conversation as processing.
    4. Dispatch a Celery task to generate the assistant reply.
    5. Return immediately without waiting for the AI response.
    """

    serializer_class = ConversationSerializer
    
    def get_queryset(self):
        # Only return conversations owned by the current user.
        # prefetch_related reduces extra DB queries when loading messages.
        queryset = (
            Conversation.objects
            .filter(user=self.request.user)
            .prefetch_related('messages')
        )

        search = self.request.query_params.get("search")

        if search:
            queryset = queryset.filter(messages__content__icontains=search)

        return queryset.distinct()


    def perform_create(self, serializer):
         # Attach the logged-in user automatically when creating a conversation.
        serializer.save(user=self.request.user)
    

    @action(detail=True, methods=['post'])
    def send_message(self, request, pk=None):
        """
        Save a user message and trigger async AI reply generation.

        The API returns processing immediately.
        The assistant response will be created later by Celery.
        """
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


        # Pass only the message ID to Celery.
        # This avoids serializing Django model instances across processes.

        generate_ai_reply.delay(user_message.id)

        return Response(
            {
                'message': MessageSerializer(user_message).data,
                'conversation_status': conversation.status,
                'status': 'processing',
            },
            status=status.HTTP_201_CREATED
        )

