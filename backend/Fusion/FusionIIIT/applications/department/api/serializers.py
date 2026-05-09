"""
api/serializers.py — Department Module (Refactored)
Explicit field definitions replace fields = '__all__' (R7).
Input validation moved into serializers where applicable (R4).
"""
from rest_framework import serializers

from applications.department.models import Announcements, Information, Lab, Feedback, Facility, StockItem, StockRequest, MemberProfile
from applications.academic_information.models import Spi, Student
from applications.globals.models import Designation, ExtraInfo, HoldsDesignation, Faculty
from applications.eis.models import faculty_about, emp_research_projects


class AnnouncementSerializer(serializers.ModelSerializer):
    class Meta:
        model  = Announcements
        fields = ['id', 'maker_id', 'ann_date', 'message', 'batch', 'department', 'programme', 'upload_announcement', 'is_active', 'expires_at']
        extra_kwargs = {'maker_id': {'required': False}}

    def validate(self, data):
        if data.get('expires_at') and data.get('expires_at') < getattr(self.instance, 'ann_date', __import__('django').utils.timezone.now()):
            raise serializers.ValidationError("Expiry date cannot be in the past.")
        return data

    def create(self, validated_data):
        user      = self.context['request'].user
        user_info = ExtraInfo.objects.select_related('user', 'department').filter(user=user).first()
        validated_data['maker_id'] = user_info
        return Announcements.objects.create(**validated_data)


class ExtraInfoSerializer(serializers.ModelSerializer):
    class Meta:
        model  = ExtraInfo
        fields = ['id', 'user', 'user_type', 'department', 'profile_picture', 'address', 'phone_no', 'about_me']


class SpiSerializer(serializers.ModelSerializer):
    class Meta:
        model  = Spi
        fields = ['id', 'student_id', 'semester', 'spi']


class StudentSerializer(serializers.ModelSerializer):
    first_name = serializers.CharField(source='id.user.first_name', read_only=True)
    last_name  = serializers.CharField(source='id.user.last_name',  read_only=True)

    class Meta:
        model  = Student
        fields = ['id', 'programme', 'batch', 'specialization', 'cpi', 'category', 'hall_no', 'room_no', 'first_name', 'last_name']


class DesignationSerializer(serializers.ModelSerializer):
    class Meta:
        model  = Designation
        fields = ['id', 'name', 'full_name', 'designation_extra_info']


class HoldsDesignationSerializer(serializers.ModelSerializer):
    class Meta:
        model  = HoldsDesignation
        fields = ['id', 'user', 'designation', 'working', 'start_date', 'end_date']


class FacultySerializer(serializers.ModelSerializer):
    class Meta:
        model  = Faculty
        fields = ['id', 'department', 'faculty_about', 'research_interest', 'profile_picture']


class faculty_aboutSerializer(serializers.ModelSerializer):
    class Meta:
        model  = faculty_about
        fields = ['id', 'user_id', 'about']


class emp_research_projectsSerializer(serializers.ModelSerializer):
    class Meta:
        model  = emp_research_projects
        fields = ['id', 'faculty_id', 'project_title', 'funding_agency', 'status', 'year']


class InformationSerializer(serializers.ModelSerializer):
    department_name = serializers.CharField(source='department.name', read_only=True)
    
    class Meta:
        model  = Information
        fields = ['id', 'department', 'department_name', 'phone_number', 'email', 'about', 'vision', 'facilites', 'labs']


class LabSerializer(serializers.ModelSerializer):
    class Meta:
        model  = Lab
        fields = ['id', 'department', 'location', 'name', 'capacity']

    def validate(self, data):
        required = ['department', 'location', 'name', 'capacity']
        for field in required:
            if not data.get(field):
                raise serializers.ValidationError({field: f'{field} is required.'})
        return data


class FeedbackSerializer(serializers.ModelSerializer):
    student_name = serializers.CharField(source='student.user.username', read_only=True)
    student_type = serializers.CharField(source='student.user_type', read_only=True)

    class Meta:
        model  = Feedback
        fields = ['id', 'department', 'student', 'student_name', 'student_type', 'rating', 'remark', 'status', 'created_at']
        read_only_fields = ['status', 'created_at', 'department', 'student']


class FacilitiesSerializer(serializers.ModelSerializer):
    class Meta:
        model  = Facility
        fields = ['id', 'name', 'branch', 'location', 'amount', 'picture']

class StockItemSerializer(serializers.ModelSerializer):
    class Meta:
        model = StockItem
        fields = '__all__'

class StockRequestSerializer(serializers.ModelSerializer):
    requestor_name = serializers.CharField(source='requestor.user.username', read_only=True)
    item_name = serializers.CharField(source='item.name', read_only=True)

    class Meta:
        model = StockRequest
        fields = [
            'id', 'item', 'requestor', 'quantity', 'status', 
            'created_at', 'issued_at', 'requestor_name', 'item_name'
        ]
        extra_kwargs = {'requestor': {'read_only': True}}

    def validate_quantity(self, value):
        if value <= 0:
            raise serializers.ValidationError("Quantity must be at least 1.")
        return value

class MemberProfileSerializer(serializers.ModelSerializer):
    username = serializers.CharField(source='user.user.username', read_only=True)
    
    class Meta:
        model = MemberProfile
        fields = '__all__'
        extra_kwargs = {'user': {'read_only': True}}
