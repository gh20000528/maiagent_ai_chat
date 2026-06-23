from rest_framework import serializers
from .models import Conversation, Message


class MessageSerializer(serializers.ModelSerializer):
    class Meta:
        model = Message
        fields = ['id', 'conversation','role', 'content', 'created_at']
        read_only_fields = ['id', 'role', 'created_at']
    

class ConversationSerializer(serializers.ModelSerializer):
    messages = MessageSerializer(many=True, read_only=True)

    class Meta:
        model = Conversation
        fields = ['id', 'user', 'status', 'error_message', 'create_at', 'update_at', 'messages']
        read_only_fields = ['id', 'user', 'status', 'error_message', 'create_at', 'update_at', 'messages']