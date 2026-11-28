from rest_framework import viewsets
from rest_framework.decorators import action
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response

from accounts.models import User
from accounts.permissions import IsAdminOrTeacher
from .models import Announcement, Message, MessageThread
from .serializers import AnnouncementSerializer, MessageSerializer, MessageThreadSerializer


class AnnouncementViewSet(viewsets.ModelViewSet):
    serializer_class = AnnouncementSerializer
    permission_classes = [IsAuthenticated]

    def get_queryset(self):
        qs = Announcement.objects.select_related('author')
        user = self.request.user
        if user.role == User.Role.TEACHER:
            qs = qs.filter(audience__in=['ALL', 'TEACHERS'])
        elif user.role == User.Role.STUDENT:
            qs = qs.filter(audience__in=['ALL', 'STUDENTS'])
        elif user.role == User.Role.PARENT:
            qs = qs.filter(audience__in=['ALL', 'PARENTS'])
        return qs

    def get_permissions(self):
        if self.action in ('create', 'update', 'partial_update', 'destroy'):
            return [IsAdminOrTeacher()]
        return super().get_permissions()


class MessageThreadViewSet(viewsets.ModelViewSet):
    serializer_class = MessageThreadSerializer
    permission_classes = [IsAuthenticated]

    def get_queryset(self):
        return MessageThread.objects.filter(
            participants=self.request.user
        ).prefetch_related('participants', 'messages').distinct()

    def perform_create(self, serializer):
        thread = serializer.save()
        thread.participants.add(self.request.user)
        extra = self.request.data.get('participant_ids', [])
        if extra:
            thread.participants.add(*extra)

    @action(detail=True, methods=['get', 'post'])
    def messages(self, request, pk=None):
        thread = self.get_object()
        if request.method == 'GET':
            msgs = thread.messages.select_related('sender')
            thread.messages.exclude(sender=request.user).update(is_read=True)
            return Response(MessageSerializer(msgs, many=True).data)
        serializer = MessageSerializer(data={**request.data, 'thread': thread.id}, context={'request': request})
        serializer.is_valid(raise_exception=True)
        serializer.save(thread=thread, sender=request.user)
        return Response(serializer.data, status=201)


class MessageViewSet(viewsets.ModelViewSet):
    serializer_class = MessageSerializer
    permission_classes = [IsAuthenticated]

    def get_queryset(self):
        return Message.objects.filter(
            thread__participants=self.request.user
        ).select_related('sender', 'thread')
