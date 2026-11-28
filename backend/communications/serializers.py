from rest_framework import serializers

from accounts.serializers import UserSerializer
from .models import Announcement, Message, MessageThread


class AnnouncementSerializer(serializers.ModelSerializer):
    author_name = serializers.SerializerMethodField()

    class Meta:
        model = Announcement
        fields = ('id', 'title', 'body', 'audience', 'author', 'author_name', 'pinned', 'created_at')
        read_only_fields = ('author',)

    def get_author_name(self, obj):
        return obj.author.get_full_name() or obj.author.username

    def create(self, validated_data):
        validated_data['author'] = self.context['request'].user
        return super().create(validated_data)


class MessageSerializer(serializers.ModelSerializer):
    sender_name = serializers.SerializerMethodField()
    sender_role = serializers.CharField(source='sender.role', read_only=True)

    class Meta:
        model = Message
        fields = ('id', 'thread', 'sender', 'sender_name', 'sender_role', 'body', 'created_at', 'is_read')
        read_only_fields = ('sender',)

    def get_sender_name(self, obj):
        return obj.sender.get_full_name() or obj.sender.username

    def create(self, validated_data):
        validated_data['sender'] = self.context['request'].user
        msg = super().create(validated_data)
        thread = msg.thread
        thread.save()  # touch updated_at
        return msg


class MessageThreadSerializer(serializers.ModelSerializer):
    participants_detail = UserSerializer(source='participants', many=True, read_only=True)
    last_message = serializers.SerializerMethodField()
    unread_count = serializers.SerializerMethodField()
    student_name = serializers.SerializerMethodField()

    class Meta:
        model = MessageThread
        fields = (
            'id', 'subject', 'student', 'student_name', 'participants',
            'participants_detail', 'created_at', 'updated_at', 'last_message', 'unread_count'
        )

    def get_last_message(self, obj):
        msg = obj.messages.order_by('-created_at').first()
        return MessageSerializer(msg).data if msg else None

    def get_unread_count(self, obj):
        user = self.context['request'].user
        return obj.messages.filter(is_read=False).exclude(sender=user).count()

    def get_student_name(self, obj):
        if obj.student:
            return obj.student.get_full_name() or obj.student.username
        return None
