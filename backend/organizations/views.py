from django.shortcuts import render
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response
from rest_framework.views import APIView
from .models import Membership
from .mixins import OrganizationContextMixin
from .permissions import IsOrganizationMember, IsOrganizationAdmin
from rest_framework import serializers
from drf_spectacular.utils import extend_schema


class CurrentUserResponseSerializer(serializers.Serializer):
    user = serializers.DictField()
    organization = serializers.DictField()
    membership = serializers.DictField()

class AdminOnlyResponseSerializer(serializers.Serializer):
    message = serializers.CharField()
    organization = serializers.CharField()
    role = serializers.CharField()

class CurrentUserView(OrganizationContextMixin, APIView):
    permission_classes = [IsAuthenticated, IsOrganizationMember]
    @extend_schema(
            operation_id = 'organization_current_user',
            responses = CurrentUserResponseSerializer,
            description = "Retrieve the authenticated user's organization membership details.",
    )

    def get(self, request, organization_id):
        organization, membership = self.get_organization_context()

        return Response({
            'user': {
                'id': request.user.id,
                'username': request.user.username,
                'email': request.user.email,
            },
            'organization': {
                'id': organization.id,
                'name': organization.name,
                'slug': organization.slug,
            },
            'membership': {
                'id': membership.id,
                'role': membership.role,
            },
        })

class AdminOnlyView(OrganizationContextMixin, APIView):
    permission_classes = [IsAuthenticated, IsOrganizationAdmin]

    @extend_schema(
            operation_id = 'organization_admin_test',
            responses = AdminOnlyResponseSerializer,
            description = "Verify that the authenticated user has administrator access to the organization.",
    )

    def get(self, request, organization_id):
        organization, membership = self.get_organization_context()
        return Response({
            'message': 'Admin access granted.',
            'organization': organization.name,
            'role': membership.role,
        })
