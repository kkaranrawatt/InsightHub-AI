from rest_framework.permissions import BasePermission
from .models import Membership
from .utils import get_organization_membership

class IsOrganizationMember(BasePermission):
    """ Allows access only if the authenticated
    user is a member of the organization
        specified in the URL. """

    def has_permission(self, request, view):
        organization_id = view.kwargs.get('organization_id')
        if not organization_id:
            return False

        membership = get_organization_membership(request, organization_id,)

        return membership is not None


class IsOrganizationAdmin(BasePermission):
    """ Allows access only to ADMIN members
    of the organization specified in the URL. """

    def has_permission(self, request, view):
        organization_id = view.kwargs.get('organization_id')
        if not organization_id:
            return False

        membership = get_organization_membership(request, organization_id)
        return (membership is not None and membership.role == 'ADMIN')

class IsOrganizationManager(BasePermission):
    """ Allows access to ADMIN and MANAGER members
    of the organization specified in the URL. """

    def has_permission(self, request, view):
        organization_id = view.kwargs.get('organization_id')
        if not organization_id:
            return False
        membership = get_organization_membership(request, organization_id,)

        return (membership is not None and membership.role in ['ADMIN', 'MANAGER',])
