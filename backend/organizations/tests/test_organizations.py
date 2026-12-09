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

    def test_admin_can_list_organization_members(self):
        self.client.force_authenticate(user= self.admin)
        response= self.client.get(f'/api/organizations/{self.organization1.id}/members/')
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(len(response.data), 3)

    def test_admin_can_add_existing_user_to_organization(self):
        self.client.force_authenticate(user= self.admin)
        response= self.client.post(f'/api/organizations/{self.organization1.id}/members/',
                                   {
                                       'email': self.other_user.email,
                                       'role': 'EMPLOYEE',
                                   }, format= 'json')
        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        self.assertEqual(response.data['user_email'], self.other_user.email)
        self.assertTrue(
            Membership.objects.filter(
                user= self.other_user,
                organization= self.organization1,
                role= 'EMPLOYEE',
            ).exists()
        )

    def test_admin_cannot_add_duplicate_member(self):
        self.client.force_authenticate(user= self.admin)
        response= self.client.post(f'/api/organizations/{self.organization1.id}/members/',
                                   {
                                       'email': self.employee.email,
                                       'role': 'EMPLOYEE'
                                   }, format= 'json')
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)

    def test_admin_cannot_add_user_with_unknown_email(self):
        self.client.force_authenticate(user= self.admin)
        response= self.client.post(f'/api/organizations/{self.organization1.id}/members/',
                                   {
                                       'email': 'unknown@test.com',
                                       'role': 'EMPLOYEE'
                                   }, format= 'json')
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)

    def test_admin_can_update_member_role(self):
        self.client.force_authenticate(user= self.admin)
        membership= Membership.objects.get(
            user= self.employee,
            organization= self.organization1
        )
        response= self.client.patch(
            f'/api/organizations/{self.organization1.id}/members/{membership.id}/',
            {'role': 'MANAGER'},
            format= 'json'
        )
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        membership.refresh_from_db()
        self.assertEqual(membership.role, 'MANAGER')

    def test_admin_can_remove_member(self):
        self.client.force_authenticate(user= self.admin)
        membership= Membership.objects.get(
            user= self.employee,
            organization= self.organization1
        )
        response= self.client.delete(f'/api/organizations/{self.organization1.id}/members/{membership.id}/')
        self.assertEqual(response.status_code, status.HTTP_204_NO_CONTENT)
        self.assertFalse(
            Membership.objects.filter(id= membership.id).exists()
        )

    def test_last_admin_cannot_be_demoted(self):
        self.client.force_authenticate(user= self.admin)
        membership= Membership.objects.get(
            user= self.admin,
            organization= self.organization1
        )
        response= self.client.patch(
            f'/api/organizations/{self.organization1.id}/members/{membership.id}/',
            {'role': 'EMPLOYEE'},
            format= 'json'
        )
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)
        membership.refresh_from_db()
        self.assertEqual(membership.role, 'ADMIN')

    def test_last_admin_cannot_be_removed(self):
        self.client.force_authenticate(user= self.admin)
        membership= Membership.objects.get(
            user= self.admin,
            organization= self.organization1
        )
        response= self.client.delete(
            f'/api/organizations/{self.organization1.id}/members/{membership.id}/'
        )
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)
        self.assertTrue(
            Membership.objects.filter(
                user= self.admin,
                organization= self.organization1,
                role= 'ADMIN',
            ).exists()
        )

    def test_admin_cannot_modify_membership_from_another_organization(self):
        self.client.force_authenticate(user= self.admin)
        other_membership= Membership.objects.get(
            user= self.other_user,
            organization= self.organization2
        )
        response= self.client.patch(
            f'/api/organizations/{self.organization1.id}/members/{other_membership.id}/',
            {'role':'EMPLOYEE'},
            format= 'json'
        )
        self.assertEqual(response.status_code, status.HTTP_404_NOT_FOUND)
        other_membership.refresh_from_db()
        self.assertEqual(other_membership.role, 'MANAGER')

    def test_manager_cannot_manage_organization_members(self):
        self.client.force_authenticate(user= self.manager)
        membership= Membership.objects.get(
            user= self.employee,
            organization= self.organization1
        )
        base_url= f'/api/organizations/{self.organization1.id}/members/'
        detail_url= f'{base_url}{membership.id}/'
        get_response= self.client.get(base_url)
        post_response= self.client.post(
            base_url,
            {'email': self.other_user.email, 'role': 'EMPLOYEE'},
            format= 'json'
        )
        patch_response= self.client.patch(
            detail_url,
            {'role': "MANAGER"},
            format= 'json'
        )
        delete_response= self.client.delete(detail_url)
        self.assertEqual(get_response.status_code, status.HTTP_403_FORBIDDEN)
        self.assertEqual(post_response.status_code, status.HTTP_403_FORBIDDEN)
        self.assertEqual(patch_response.status_code, status.HTTP_403_FORBIDDEN)
        self.assertEqual(delete_response.status_code, status.HTTP_403_FORBIDDEN)

    def test_employee_cannot_manage_organization_members(self):
        self.client.force_authenticate(user= self.employee)
        membership= Membership.objects.get(
            user= self.manager,
            organization= self.organization1
        )
        base_url= f'/api/organizations/{self.organization1.id}/members/'
        detail_url= f'{base_url}{membership.id}/'
        get_response= self.client.get(base_url)
        post_response= self.client.post(
            base_url,
            {'email': self.other_user.email, 'role': 'EMPLOYEE'},
            format= 'json'
        )
        patch_response= self.client.patch(
            detail_url,
            {'role': 'MANAGER'},
            format= 'json'
        )
        delete_response= self.client.delete(detail_url)
        self.assertEqual(get_response.status_code, status.HTTP_403_FORBIDDEN)
        self.assertEqual(post_response.status_code, status.HTTP_403_FORBIDDEN)
        self.assertEqual(patch_response.status_code, status.HTTP_403_FORBIDDEN)
        self.assertEqual(delete_response.status_code, status.HTTP_403_FORBIDDEN)


# Create your tests here.
