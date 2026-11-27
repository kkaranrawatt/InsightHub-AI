from django.test import TestCase
from django.contrib.auth import get_user_model
from rest_framework import status
from rest_framework.test import APIClient
from organizations.models import Organization, Membership
from apps.projects.models import Project

User= get_user_model()

class ProjectAPITestCase(TestCase):
    def setUp(self):
        self.client = APIClient()
        self.manager = User.objects.create_user(
            email= 'manager@example.com', password= 'Test1234',)
        self.employee = User.objects.create_user(
            email= 'employee@example.com', password= 'Test1234',)
        self.organization= Organization.objects.create(
            name='Test Organization',
            slug= 'test-organization',
        )
        Membership.objects.create(
            user=self.manager, organization= self.organization, role= 'MANAGER',
        )
        Membership.objects.create(
            user= self.employee, organization= self.organization, role= 'EMPLOYEE',
        )
        self.project = Project.objects.create(
            organization= self.organization,
            name= 'Test Project',
            description= 'Project for automated testing',
        )
        self.other_organization = Organization.objects.create(
            name='Other Test Organization',
            slug= 'other-test-organization',
        )
        self.other_project = Project.objects.create(
            organization= self.other_organization,
            name= 'Other Organization Project',
            description= 'This project belongs to a different organization',
        )
        self.admin= User.objects.create_user(
            email= 'admin@example.com', password= 'Test123!',
        )
        Membership.objects.create(
            user= self.admin, organization= self.organization, role= 'ADMIN',
        )
        self.list_url = (
            f"/api/organizations/{self.organization.id}/projects/")

        self.detail_url = (
            f"{self.list_url}{self.project.id}/")

    def test_unauthenticated_user_cannot_list_projects(self):
        response= self.client.get(self.list_url)
        self.assertEqual(response.status_code, status.HTTP_401_UNAUTHORIZED,)

    def test_manager_can_list_projects(self):
        self.client.force_authenticate(user= self.manager)
        response= self.client.get(self.list_url)
        self.assertEqual(response.status_code, status.HTTP_200_OK,)
        self.assertEqual(response.data['count'], 1)

    def test_manager_can_create_project(self):
        self.client.force_authenticate(user= self.manager)
        response = self.client.post(self.list_url,{
            "name": "New Automated Project",
            "description": "Created during test",
        },format='json',
        )
        self.assertEqual(response.status_code, status.HTTP_201_CREATED,)
        self.assertTrue(
            Project.objects.filter(
                organization= self.organization, name= 'New Automated Project',
            ).exists()
        )

    def test_employee_cannot_create_project(self):
        self.client.force_authenticate(user= self.employee)
        response= self.client.post(self.list_url,{
            "name": "Employee Test Project",
            "description": "Should not be created",
        },
        format= 'json',)
        self.assertEqual(response.status_code, status.HTTP_403_FORBIDDEN,)

    def test_manager_cannot_delete_project(self):
        self.client.force_authenticate(user= self.manager)
        response= self.client.delete(self.detail_url)
        self.assertEqual(response.status_code, status.HTTP_403_FORBIDDEN,)
        self.assertTrue(Project.objects.filter(id= self.project.id). exists())

    def test_admin_can_delete_project(self):
        self.client.force_authenticate(user= self.admin)
        response= self.client.delete(self.detail_url)
        self.assertEqual(response.status_code, status.HTTP_204_NO_CONTENT,)
        self.assertFalse(Project.objects.filter(id=self.project.id).exists())

    def test_manager_cannot_see_other_organization_projects(self):
        self.client.force_authenticate(user= self.manager)
        response= self.client.get(self.list_url)
        self.assertEqual(response.status_code, status.HTTP_200_OK,)
        returned_project_ids= [
            project['id'] for project in response.data['results']
        ]
        self.assertNotIn(self.other_project.id, returned_project_ids,)

    def test_manager_cannot_access_other_organization_project(self):
        self.client.force_authenticate(user= self.manager)
        response= self.client.get(
            f"{self.list_url}{self.other_project.id}/"
        )
        self.assertEqual(response.status_code, status.HTTP_404_NOT_FOUND,)









# Create your tests here.
