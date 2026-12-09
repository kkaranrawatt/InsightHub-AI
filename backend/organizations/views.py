from django.shortcuts import render
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response
from rest_framework import status
from rest_framework.views import APIView
from .models import Membership, Organization
from .mixins import OrganizationContextMixin
from .permissions import IsOrganizationMember, IsOrganizationAdmin
from rest_framework import serializers
from drf_spectacular.utils import extend_schema
from .serializers import (MembershipReadSerializer, MembershipCreateSerializer, MembershipRoleUpdateSerializer,)
from django.db import transaction
from django.shortcuts import get_object_or_404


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

class OrganizationMemberListCreateView(OrganizationContextMixin, APIView):
    permission_classes = [IsAuthenticated, IsOrganizationAdmin]

    @extend_schema(
        operation_id= 'organization_list_members',
        responses= MembershipReadSerializer(many= True),
        description= "List all members of the organization. Admin access required.",
    )
    def get(self, request, organization_id):
        organization, membership= self.get_organization_context()
        members= Membership.objects.filter(organization= organization).select_related('user').order_by('id')
        serializer= MembershipReadSerializer(members, many= True)
        return Response(serializer.data, status= status.HTTP_200_OK)

    @extend_schema(
        operation_id= 'organization_add_member',
        request= MembershipCreateSerializer,
        responses= {201: MembershipReadSerializer},
        description= 'Add an existing registered user to the organization. Admin access required.',
    )
    def post(self, request, organization_id):
        organization, membership= self.get_organization_context()
        serializer= MembershipCreateSerializer(data= request.data, context= {'organization': organization})
        serializer.is_valid(raise_exception= True)
        new_membership= serializer.save()
        response_serializer= MembershipReadSerializer(new_membership)
        return Response(response_serializer.data, status= status.HTTP_201_CREATED)

class OrganizationMemberDetailView(OrganizationContextMixin, APIView):
    permission_classes= [IsAuthenticated, IsOrganizationAdmin]

    def get_member(self, organization, membership_id):
        return get_object_or_404(
            Membership.objects.select_for_update().select_related('user'),
            id= membership_id,
            organization= organization
        )
    @extend_schema(
        operation_id= 'organization_update_member_role',
        request= MembershipRoleUpdateSerializer,
        responses= MembershipReadSerializer,
        description= 'Update an organization member role. Admin access required.'
    )
    def patch(self, request, organization_id, membership_id):
        with transaction.atomic():
            organization= Organization.objects.select_for_update().get(id= organization_id)
            member= self.get_member(organization, membership_id)
            serializer= MembershipRoleUpdateSerializer(
                member, data= request.data, partial= True
            )
            serializer.is_valid(raise_exception= True)
            if 'role' not in serializer.validated_data:
                raise serializers.ValidationError({'role': 'This field is required.'})
            new_role= serializer.validated_data['role']
            if member.role == 'ADMIN' and new_role!= 'ADMIN':
                admin_count= Membership.objects.filter(
                    organization= organization, role= 'ADMIN'
                ).count()
                if admin_count <=1:
                    raise serializers.ValidationError(
                        {'role': 'You cannot demote the last ADMIN of this organization.'}
                    )
            updated_member= serializer.save()
            response_serializer= MembershipReadSerializer(updated_member)
            return Response(response_serializer.data, status= status.HTTP_200_OK)
    @extend_schema(
        operation_id= 'organization_remove_member',
        responses= {204: None},
        description= 'Remove a member from the organization. Admin access required.'
    )
    def delete(self, request, organization_id, membership_id):
        with transaction.atomic():
            organization= Organization.objects.select_for_update().get(
                id= organization_id
            )
            member= self.get_member(organization, membership_id)

            if member.role== 'ADMIN':
                admin_count= Membership.objects.filter(
                    organization= organization, role= 'ADMIN'
                ).count()
                if admin_count <=1:
                    raise serializers.ValidationError(
                        {'role': 'You cannot remove the last ADMIN of this organization.'}
                    )
            member.delete()
        return Response(status= status.HTTP_204_NO_CONTENT)