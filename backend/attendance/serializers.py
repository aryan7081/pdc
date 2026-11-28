from rest_framework import serializers

from .models import AttendanceRecord, AttendanceSession


class AttendanceRecordSerializer(serializers.ModelSerializer):
    student_name = serializers.SerializerMethodField()
    admission_no = serializers.CharField(source='student.student_profile.admission_no', read_only=True, default='')

    class Meta:
        model = AttendanceRecord
        fields = (
            'id', 'session', 'student', 'student_name', 'admission_no',
            'status', 'marked_at', 'method'
        )

    def get_student_name(self, obj):
        return obj.student.get_full_name() or obj.student.username


class AttendanceSessionSerializer(serializers.ModelSerializer):
    class_room_name = serializers.CharField(source='class_room.display_name', read_only=True)
    teacher_name = serializers.SerializerMethodField()
    subject_name = serializers.CharField(source='subject.name', read_only=True, default=None)
    qr_payload = serializers.CharField(read_only=True)
    present_count = serializers.SerializerMethodField()
    total_students = serializers.SerializerMethodField()
    records = AttendanceRecordSerializer(many=True, read_only=True)

    class Meta:
        model = AttendanceSession
        fields = (
            'id', 'class_room', 'class_room_name', 'teacher', 'teacher_name',
            'subject', 'subject_name', 'date', 'period', 'token', 'qr_payload',
            'is_active', 'expires_at', 'created_at', 'present_count',
            'total_students', 'records'
        )
        read_only_fields = ('teacher', 'token')
        extra_kwargs = {
            'expires_at': {'required': False},
            'subject': {'required': False, 'allow_null': True},
        }

    def get_teacher_name(self, obj):
        return obj.teacher.get_full_name() or obj.teacher.username

    def get_present_count(self, obj):
        return obj.records.filter(status__in=['PRESENT', 'LATE']).count()

    def get_total_students(self, obj):
        return obj.class_room.students.count()

    def create(self, validated_data):
        validated_data['teacher'] = self.context['request'].user
        return super().create(validated_data)


class MarkQRSerializer(serializers.Serializer):
    token = serializers.UUIDField()
    student_id = serializers.IntegerField(required=False)
    status = serializers.ChoiceField(
        choices=AttendanceRecord.Status.choices, default=AttendanceRecord.Status.PRESENT
    )


class ManualMarkSerializer(serializers.Serializer):
    session_id = serializers.IntegerField()
    records = serializers.ListField(
        child=serializers.DictField(child=serializers.CharField()), allow_empty=False
    )
