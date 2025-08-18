from django.urls import path
from .views import signup, logout_get

urlpatterns = [
    path('signup/', signup, name='signup'),
    path('logout/', logout_get, name='logout'),
]
