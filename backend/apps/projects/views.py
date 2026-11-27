from django.shortcuts import get_object_or_404
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response
from rest_framework.views import APIView
from organizations.mixins import OrganizationContextMixin
from organizations.permissions import (
    IsOrganizationAdmin,
    IsOrganizationManager,
    IsOrganizationMember,)
from .models import Project
from .serializers import ProjectSerializer
from .pagination import ProjectPagination
from rest_framework.filters import SearchFilter
from django_filters.rest_framework import DjangoFilterBackend
from rest_framework.filters import OrderingFilter
from rest_framework import serializers
from drf_spectacular.utils import extend_schema, inline_serializer


ProjectPaginatedResponseSerializer = inline_serializer(
    name = 'ProjectPaginatedResponse',
    fields = {
        'count': serializers.IntegerField(),
        'next' : serializers.URLField(allow_null = True),
        'previous' : serializers.URLField(allow_null = True),
        'results' : ProjectSerializer(many=True),
    },
)

class ProjectListCreateView(OrganizationContextMixin, APIView):
    filter_backends = [SearchFilter, DjangoFilterBackend, OrderingFilter]
    search_fields = ['name', 'description']
    filterset_fields = ['is_active']
    ordering_fields = ['name', 'created_at', 'updated_at', 'id']
    ordering = ['id']

    def get_permissions(self):
        if self.request.method == 'POST':
            return [IsAuthenticated(), IsOrganizationManager(),]
        return [IsAuthenticated(), IsOrganizationMember(),]
    @extend_schema(
            operation_id = 'project_list',
            responses = ProjectPaginatedResponseSerializer,
            description = ("List projects belonging to the selected organization. "
            "Supports pagination, search, filtering, and ordering."),
    )


    def get(self, request, organization_id):
        organization, membership = (self.get_organization_context())
        projects = (Project.objects.for_organization(organization).select_related('organization'))

        for backend in self.filter_backends:
            projects= backend().filter_queryset(request, projects, self)

        paginator= ProjectPagination()
        page= paginator.paginate_queryset(projects, request, view= self,)
        serializer = ProjectSerializer(page, many= True,)
        return paginator.get_paginated_response(serializer.data)
    @extend_schema(
            operation_id = 'project_create',
            request = ProjectSerializer,
            responses = {201: ProjectSerializer},
            description = "Create a project inside the selected organization. Requires ADMIN or MANAGER access.",
    )

    def post(self, request, organization_id):
        organization, membership= (self.get_organization_context())
        serializer = ProjectSerializer(data= request.data,
                                       context= {'organization': organization})
        serializer.is_valid(raise_exception = True)
        project = serializer.save(organization= organization)
        return Response(ProjectSerializer(project).data, status = 201,)

class ProjectDetailView(OrganizationContextMixin, APIView):
    def get_permissions(self):
        if self.request.method == 'DELETE':
            permission_classes = [IsAuthenticated, IsOrganizationAdmin,]
        elif self.request.method == 'PATCH':
            permission_classes = [IsAuthenticated, IsOrganizationManager,]
        else:
            permission_classes = [IsAuthenticated, IsOrganizationMember,]

        return [permission() for permission in permission_classes]

    def get_object(self, organization, project_id):
        return get_object_or_404(Project.objects.for_organization(organization).select_related('organization'), id=project_id,)
    @extend_schema(
            operation_id = 'projects_retrieve',
            responses = ProjectSerializer,
            description = "Retrieve a project belonging to the selected organization.",
    )

    def get(self, request, organization_id, project_id):
        organization, membership = (self.get_organization_context())
        project = self.get_object(organization, project_id)
        serializer = ProjectSerializer(project)
        return Response(serializer.data)
    @extend_schema(
            operation_id = 'projects_update',
            request = ProjectSerializer,
            responses = ProjectSerializer,
            description = "Partially update a project. Requires ADMIN or MANAGER access.",
    )

    def patch(self, request, organization_id, project_id):
        organization, membership = (self.get_organization_context())
        project = self.get_object(organization, project_id)
        serializer = ProjectSerializer(project, data= request.data, partial= True, context ={'organization': organization},)
        serializer.is_valid(raise_exception= True)
        serializer.save()
        return Response(serializer.data)
    @extend_schema(
            operation_id = 'projects_delete',
            request = None,
            responses = {204: None},
            description = "Delete a project. Requires ADMIN access.",
    )

    def delete(self, request, organization_id, project_id):
        organization, membership = self.get_organization_context()
        project = self.get_object(organization, project_id)
        project.delete()
        return Response(status= 204)
