from django.urls import path
from .views import CurrentUserView, AdminOnlyView

urlpatterns = [
    path('<int:organization_id>/me/', CurrentUserView.as_view(), name='current_user'),
    path('<int:organization_id>/admin-test/', AdminOnlyView.as_view(), name= 'admin-test'),
]