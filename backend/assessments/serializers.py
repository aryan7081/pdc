from rest_framework import serializers

from .models import Assignment, Exam, ExamResult, Submission


class AssignmentSerializer(serializers.ModelSerializer):
    subject_name = serializers.CharField(source='subject.name', read_only=True)
    class_room_name = serializers.CharField(source='class_room.display_name', read_only=True)
    teacher_name = serializers.SerializerMethodField()
    submission_count = serializers.SerializerMethodField()

    class Meta:
        model = Assignment
        fields = (
            'id', 'title', 'description', 'subject', 'subject_name',
            'class_room', 'class_room_name', 'teacher', 'teacher_name',
            'due_date', 'max_score', 'created_at', 'submission_count'
        )
        read_only_fields = ('teacher',)

    def get_teacher_name(self, obj):
        return obj.teacher.get_full_name() or obj.teacher.username

    def get_submission_count(self, obj):
        return obj.submissions.count()

    def create(self, validated_data):
        validated_data['teacher'] = self.context['request'].user
        return super().create(validated_data)


class SubmissionSerializer(serializers.ModelSerializer):
    student_name = serializers.SerializerMethodField()
    assignment_title = serializers.CharField(source='assignment.title', read_only=True)

    class Meta:
        model = Submission
        fields = (
            'id', 'assignment', 'assignment_title', 'student', 'student_name',
            'content', 'file_url', 'submitted_at', 'score', 'feedback', 'status'
        )

    def get_student_name(self, obj):
        return obj.student.get_full_name() or obj.student.username


class ExamSerializer(serializers.ModelSerializer):
    subject_name = serializers.CharField(source='subject.name', read_only=True)
    class_room_name = serializers.CharField(source='class_room.display_name', read_only=True)

    class Meta:
        model = Exam
        fields = (
            'id', 'title', 'subject', 'subject_name', 'class_room',
            'class_room_name', 'date', 'max_score'
        )


class ExamResultSerializer(serializers.ModelSerializer):
    student_name = serializers.SerializerMethodField()
    exam_title = serializers.CharField(source='exam.title', read_only=True)
    max_score = serializers.DecimalField(source='exam.max_score', max_digits=6, decimal_places=2, read_only=True)
    percentage = serializers.SerializerMethodField()

    class Meta:
        model = ExamResult
        fields = (
            'id', 'exam', 'exam_title', 'student', 'student_name',
            'score', 'max_score', 'percentage', 'grade_letter'
        )

    def get_student_name(self, obj):
        return obj.student.get_full_name() or obj.student.username

    def get_percentage(self, obj):
        if obj.exam.max_score:
            return round(float(obj.score) / float(obj.exam.max_score) * 100, 1)
        return 0
