from .models import Membership

def get_organization_membership(request, organization_id):
    """
    Return the authenticated user's membership
    for the requested organization.

    The result is cached on the request object
    to avoid duplicate database queries.
    """

    cache_key = f"organization_membership_{organization_id}"
    if hasattr(request, cache_key):
        return getattr(request, cache_key)

    membership = (Membership.objects.select_related('organization'). filter(
        user= request.user,
        organization_id = organization_id
    ).first()
    )
    setattr(request, cache_key, membership)
    return membership
