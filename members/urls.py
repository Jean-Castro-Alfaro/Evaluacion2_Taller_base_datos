from django.urls import path
from . import views

urlpatterns = [
    path("", views.members, name="home"),
    path("members/", views.members, name="members"),
    path("agregar/", views.add_record, name="add-record"),
    path("api/v1/<slug:resource>/", views.ResourceView.as_view(), name="api-resource-list"),
    path("api/v1/<slug:resource>/<int:pk>/", views.ResourceView.as_view(), name="api-resource-detail"),
]