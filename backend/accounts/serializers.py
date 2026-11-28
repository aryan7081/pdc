from django.contrib.auth import authenticate
from rest_framework import serializers

from .models import ParentProfile, StudentProfile, TeacherProfile, User


class StudentProfileSerializer(serializers.ModelSerializer):
    class_room_name = serializers.CharField(source='class_room.name', read_only=True, default=None)
    parent_name = serializers.SerializerMethodField()

    class Meta:
        model = StudentProfile
        fields = (
            'id', 'admission_no', 'class_room', 'class_room_name', 'parent',
            'parent_name', 'date_of_birth', 'blood_group'
        )

    def get_parent_name(self, obj):
        if obj.parent:
            return obj.parent.get_full_name() or obj.parent.username
        return None


class TeacherProfileSerializer(serializers.ModelSerializer):
    class Meta:
        model = TeacherProfile
        fields = ('id', 'employee_id', 'subjects', 'classes')


class ParentProfileSerializer(serializers.ModelSerializer):
    class Meta:
        model = ParentProfile
        fields = ('id', 'occupation', 'address')


class UserSerializer(serializers.ModelSerializer):
    student_profile = StudentProfileSerializer(read_only=True)
    teacher_profile = TeacherProfileSerializer(read_only=True)
    parent_profile = ParentProfileSerializer(read_only=True)
    full_name = serializers.SerializerMethodField()

    class Meta:
        model = User
        fields = (
            'id', 'username', 'email', 'first_name', 'last_name', 'full_name',
            'role', 'phone', 'avatar', 'student_profile', 'teacher_profile', 'parent_profile'
        )
        read_only_fields = ('id',)

    def get_full_name(self, obj):
        return obj.get_full_name() or obj.username


class UserCreateSerializer(serializers.ModelSerializer):
    password = serializers.CharField(write_only=True, min_length=6)
    admission_no = serializers.CharField(required=False, allow_blank=True)
    employee_id = serializers.CharField(required=False, allow_blank=True)
    class_room = serializers.IntegerField(required=False, allow_null=True)
    parent_id = serializers.IntegerField(required=False, allow_null=True)

    class Meta:
        model = User
        fields = (
            'id', 'username', 'email', 'password', 'first_name', 'last_name',
            'role', 'phone', 'admission_no', 'employee_id', 'class_room', 'parent_id'
        )

    def create(self, validated_data):
        admission_no = validated_data.pop('admission_no', '')
        employee_id = validated_data.pop('employee_id', '')
        class_room_id = validated_data.pop('class_room', None)
        parent_id = validated_data.pop('parent_id', None)
        password = validated_data.pop('password')
        user = User(**validated_data)
        user.set_password(password)
        user.save()

        if user.role == User.Role.STUDENT:
            from academics.models import ClassRoom
            class_room = ClassRoom.objects.filter(id=class_room_id).first() if class_room_id else None
            parent = User.objects.filter(id=parent_id, role=User.Role.PARENT).first() if parent_id else None
            StudentProfile.objects.create(
                user=user,
                admission_no=admission_no or f'STU-{user.id:04d}',
                class_room=class_room,
                parent=parent,
            )
        elif user.role == User.Role.TEACHER:
            TeacherProfile.objects.create(
                user=user,
                employee_id=employee_id or f'TCH-{user.id:04d}',
            )
        elif user.role == User.Role.PARENT:
            ParentProfile.objects.create(user=user)

        return user


class LoginSerializer(serializers.Serializer):
    username = serializers.CharField()
    password = serializers.CharField(write_only=True)

    def validate(self, attrs):
        user = authenticate(username=attrs['username'], password=attrs['password'])
        if not user:
            raise serializers.ValidationError('Invalid username or password.')
        if not user.is_active:
            raise serializers.ValidationError('Account is disabled.')
        attrs['user'] = user
        return attrs
