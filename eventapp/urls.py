from django.urls import path
from . import views

urlpatterns = [
    path('signup/', views.signup),
    path('login/', views.login),

    path('events/', views.event_list),
    path('events/<int:id>/', views.event_detail),

    path('register/', views.register_event),
    path('my-registrations/', views.my_registrations),
    path('cancel/<int:id>/', views.cancel_registration),
    path('', views.home),
]