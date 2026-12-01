from rest_framework.test import APITestCase
from rest_framework import status
from apps.users.models import User
from organizations.models import Organization, Membership

class OrganizationAPITests(APITestCase):
    def setUp(self):
        self.organization1 = Organization.objects.create(name= 'ABC Technologies', slug= 'abc',)
        self.organization2 = Organization.objects.create(name= 'XYZ Solutions', slug= 'xyz',)
        self.admin= User.objects.create_user(
            email= 'admin@test.com',
            password= 'TestPassword123',
        )
        self.manager= User.objects.create_user(
            email= 'manager@test.com',
            password= 'TestPassword123',
        )
        self.employee= User.objects.create_user(
            email= 'employee@test.com',
            password= 'TestPassword123',
        )
        self.other_user= User.objects.create_user(
            email= 'other@test.com',
            password= 'TestPassword123',
        )
        Membership.objects.create(user= self.admin, organization= self.organization1, role= 'ADMIN',)
        Membership.objects.create(user= self.manager, organization= self.organization1, role= 'MANAGER',)
        Membership.objects.create(user= self.employee, organization= self.organization1, role= 'EMPLOYEE',)
        Membership.objects.create(user= self.other_user, organization= self.organization2, role= 'MANAGER',)

    def test_manager_can_access_own_organization(self):
        self.client.force_authenticate(user= self.manager)
        response= self.client.get(f'/api/organizations/{self.organization1.id}/me/')
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data['organization']['name'], 'ABC Technologies',)

    def test_user_cannot_access_another_organization(self):
        self.client.force_authenticate(user= self.other_user)
        response= self.client.get(f"/api/organizations/{self.organization1.id}/me/")
        self.assertEqual(response.status_code, status.HTTP_403_FORBIDDEN)

    def test_admin_can_access_admin_endpoint(self):
        self.client.force_authenticate(user= self.admin)
        response= self.client.get(f"/api/organizations/{self.organization1.id}/admin-test/")
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data['role'], 'ADMIN')

    def test_manager_cannot_access_admin_endpoint(self):
        self.client.force_authenticate(user= self.manager)
        response= self.client.get(f"/api/organizations/{self.organization1.id}/admin-test/")
        self.assertEqual(response.status_code, status.HTTP_403_FORBIDDEN)

    def test_employee_cannot_access_admin_endpoint(self):
        self.client.force_authenticate(user= self.employee)
        response= self.client.get(f"/api/organizations/{self.organization1.id}/admin-test/")
        self.assertEqual(response.status_code, status.HTTP_403_FORBIDDEN)

    def test_unauthenticated_user_cannot_access_organization(self):
        response= self.client.get(f"/api/organizations/{self.organization1.id}/me/")
        self.assertEqual(response.status_code, status.HTTP_401_UNAUTHORIZED)





# Create your tests here.
