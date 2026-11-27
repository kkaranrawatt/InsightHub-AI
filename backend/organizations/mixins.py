from rest_framework.exceptions import NotFound
from .models import Membership
from .utils import get_organization_membership

class OrganizationContextMixin:
    """ Loads the organization and membership for the
    authenticated user based on organization_id in the URL. """

    def get_organization_context(self):
        organization_id = self.kwargs.get('organization_id')

        if not organization_id:
            raise NotFound('Organization ID not provided in the URL.')

        membership = get_organization_membership(self.request, organization_id,)
        if membership is None:
            raise NotFound('Organization not found')

        return membership.organization, membership

    def get_organization(self):
        organization, _ = self.get_organization_context()
        return organization

    def get_membership(self):
        _, membership = self.get_organization_context()
        return membership
