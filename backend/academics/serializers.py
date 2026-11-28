from rest_framework import serializers

from accounts.serializers import UserSerializer
from .models import ClassRoom, Enrollment, Subject, TimetableSlot


class ClassRoomSerializer(serializers.ModelSerializer):
    class_teacher_name = serializers.SerializerMethodField()
    student_count = serializers.SerializerMethodField()
    display_name = serializers.CharField(read_only=True)

    class Meta:
        model = ClassRoom
        fields = (
            'id', 'name', 'section', 'academic_year', 'class_teacher',
            'class_teacher_name', 'student_count', 'display_name'
        )

    def get_class_teacher_name(self, obj):
        if obj.class_teacher:
            return obj.class_teacher.get_full_name() or obj.class_teacher.username
        return None

    def get_student_count(self, obj):
        return obj.students.count()


class SubjectSerializer(serializers.ModelSerializer):
    class_room_name = serializers.CharField(source='class_room.display_name', read_only=True)

    class Meta:
        model = Subject
        fields = ('id', 'name', 'code', 'class_room', 'class_room_name')


class EnrollmentSerializer(serializers.ModelSerializer):
    student_detail = UserSerializer(source='student', read_only=True)
    class_room_name = serializers.CharField(source='class_room.display_name', read_only=True)

    class Meta:
        model = Enrollment
        fields = ('id', 'student', 'student_detail', 'class_room', 'class_room_name', 'enrolled_on')


class TimetableSlotSerializer(serializers.ModelSerializer):
    subject_name = serializers.CharField(source='subject.name', read_only=True)
    teacher_name = serializers.SerializerMethodField()
    day_name = serializers.CharField(source='get_day_of_week_display', read_only=True)
    class_room_name = serializers.CharField(source='class_room.display_name', read_only=True)

    class Meta:
        model = TimetableSlot
        fields = (
            'id', 'class_room', 'class_room_name', 'subject', 'subject_name',
            'teacher', 'teacher_name', 'day_of_week', 'day_name',
            'start_time', 'end_time', 'room'
        )

    def get_teacher_name(self, obj):
        if obj.teacher:
            return obj.teacher.get_full_name() or obj.teacher.username
        return None
