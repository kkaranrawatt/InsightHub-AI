from django.urls import path
from .views import (CurrentUserView, AdminOnlyView, OrganizationMemberListCreateView, OrganizationMemberDetailView)

urlpatterns = [
    path('<int:organization_id>/me/', CurrentUserView.as_view(), name='current_user'),
    path('<int:organization_id>/admin-test/', AdminOnlyView.as_view(), name= 'admin-test'),
    path('<int:organization_id>/members/', OrganizationMemberListCreateView.as_view(), name= 'organization-members'),
    path('<int:organization_id>/members/<int:membership_id>/', OrganizationMemberDetailView.as_view(), name= 'organization-member-detail')
]