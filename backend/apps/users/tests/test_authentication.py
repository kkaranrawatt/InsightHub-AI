from rest_framework.test import APITestCase
from rest_framework import status
from apps.users.models import User
from organizations.models import Organization, Membership

class AuthenticationAPITests(APITestCase):
    def setUp(self):
        self.email= 'auth@test.com'
        self.password= 'TestPassword123'
        self.user= User.objects.create_user(email= self.email, password= self.password,)
        self.organization= Organization.objects.create(
            name= 'Auth Test Organization',
            slug= 'auth-test',
        )
        Membership.objects.create(
            user= self.user,
            organization= self.organization,
            role= 'ADMIN',
        )
        self.token_url= '/api/auth/token/'
        self.refresh_url= '/api/auth/token/refresh/'
        self.me_url= (f"/api/organizations/{self.organization.id}/me/")

    def test_valid_credentials_return_tokens(self):
        response= self.client.post(
            self.token_url,
            {'email': self.email, 'password': self.password},
            format= 'json',
        )
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertIn('access', response.data)
        self.assertIn('refresh', response.data)

    def test_invalid_password_is_rejected(self):
        response= self.client.post(
            self.token_url,
            {'email': self.email, 'password': 'WrongPassword'},
            format= 'json',)
        self.assertEqual(response.status_code, status.HTTP_401_UNAUTHORIZED)

    def test_unknown_email_is_rejected(self):
        response= self.client.post(
            self.token_url,
            {'email': 'unknown@test.com', 'password': self.password},
            format= 'json',
        )
        self.assertEqual(response.status_code, status.HTTP_401_UNAUTHORIZED)

    def test_access_token_authenticates_user(self):
        response= self.client.post(
            self.token_url,
            {'email': self.email, 'password': self.password},
            format= 'json',
        )
        access_token= response.data['access']
        self.client.credentials(HTTP_AUTHORIZATION= f'Bearer {access_token}')
        response= self.client.get(self.me_url)
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data['user']['email'], self.email)

    def test_valid_refresh_token_returns_new_access_token(self):
        token_response= self.client.post(
            self.token_url,
            {'email': self.email, 'password': self.password},
            format= 'json',
        )
        refresh_token= token_response.data['refresh']
        response= self.client.post(
            self.refresh_url,
            {'refresh': refresh_token},
            format= 'json',
        )
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertIn('access', response.data)

    def test_invalid_refresh_token_is_rejected(self):
        response= self.client.post(
            self.refresh_url,
            {'refresh': 'invalid-refresh-token'},
            format= 'json',
        )
        self.assertEqual(response.status_code, status.HTTP_401_UNAUTHORIZED)


# Create your tests here.
