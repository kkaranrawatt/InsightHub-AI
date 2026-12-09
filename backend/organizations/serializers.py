from django.contrib.auth import get_user_model
from rest_framework import serializers
from .models import Membership

User= get_user_model()

class MembershipReadSerializer(serializers.ModelSerializer):
    user_id= serializers.IntegerField(read_only= True)
    user_email= serializers.EmailField(source= 'user.email', read_only= True)
    class Meta:
        model= Membership
        fields= ['id', 'user_id', 'user_email', 'role', 'created_at']
        read_only_fields= fields

class MembershipCreateSerializer(serializers.Serializer):
    email= serializers.EmailField()
    role= serializers.ChoiceField(choices= Membership.ROLE_CHOICES, default= 'EMPLOYEE')

    def validate_email(self, value):
        user= User.objects.filter(email__iexact= value).first()
        if user is None:
            raise serializers.ValidationError('User with this email does not exist.')
        organization= self.context['organization']
        if Membership.objects.filter(user= user, organization= organization).exists():
            raise serializers.ValidationError('User is already a member of this organization.')
        return user

    def create(self, validated_data):
        organization= self.context['organization']
        return Membership.objects.create(
            user= validated_data['email'],
            organization= organization,
            role= validated_data['role']
        )

class MembershipRoleUpdateSerializer(serializers.ModelSerializer):
    class Meta:
        model= Membership
        fields= ['role']

    def create(self, validated_data):
        organization= self.context['organization']
        return Membership.objects.create(
            user= validated_data['email'],
            organization= organization,
            role= validated_data['role']
        )