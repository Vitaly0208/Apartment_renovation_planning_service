from django.urls import path
from . import views

app_name = "rooms"

urlpatterns = [
    path("create/", views.RoomCreateView.as_view(), name="room_create"),
    path("<int:room_id>/edit/", views.RoomUpdateView.as_view(), name="room_edit"),
    path("by-slug/<slug:slug>/", views.RoomDetailView.as_view(), name="room_by_slug"),
    path("", views.RoomListView.as_view(), name="rooms_list"),
    path("<int:room_id>/", views.RoomDetailView.as_view(), name="room_detail"),
    path("available/", views.AvailableRoomsView.as_view(), name="available"),
]
