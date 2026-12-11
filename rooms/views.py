from django.contrib import messages
from django.db.models import F
from django.views.generic import CreateView, DetailView, ListView, UpdateView

from utils import DataMixin
from .forms import RoomForm, RoomSearchForm
from .models import Room


class RoomListView(DataMixin, ListView):
    model = Room
    template_name = "rooms/room_list.html"
    context_object_name = "rooms"
    title_page = "Помещения"

    def get_queryset(self):
        self.filter_form = RoomSearchForm(self.request.GET or None)
        rooms = Room.objects.all()
        if not self.filter_form.is_bound:
            return rooms.order_by("name", "pk")
        if not self.filter_form.is_valid():
            return rooms.none()

        data = self.filter_form.cleaned_data
        if data["q"]:
            rooms = rooms.filter(name__icontains=data["q"])
        if data["min_area"] is not None:
            rooms = rooms.alias(area=F("length") * F("width")).filter(
                area__gte=data["min_area"])
        area = F("length") * F("width")
        sorting = {
            "name": ("name", "pk"),
            "area": (area, "pk"),
            "-area": (area.desc(), "pk"),
        }
        return rooms.order_by(*sorting.get(data["sort"], sorting["name"]))

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context["form"] = self.filter_form
        context["pagination_label"] = "Страницы помещений"
        return context


class AvailableRoomsView(DataMixin, ListView):
    model = Room
    template_name = "rooms/available.html"
    context_object_name = "rooms"
    title_page = "Поиск помещений"

    def get_queryset(self):
        self.filter_form = RoomSearchForm(self.request.GET or None)
        self.searched = bool(
            self.request.GET.get("min_area") or self.request.GET.get("q"))
        rooms = Room.objects.all()
        if not self.searched:
            return rooms.none()
        if not self.filter_form.is_valid():
            return rooms.none()

        data = self.filter_form.cleaned_data
        if data["q"]:
            rooms = rooms.filter(name__icontains=data["q"])
        if data["min_area"] is not None:
            rooms = rooms.alias(area=F("length") * F("width")).filter(
                area__gte=data["min_area"])
        area = F("length") * F("width")
        sorting = {
            "name": ("name", "pk"),
            "area": (area, "pk"),
            "-area": (area.desc(), "pk"),
        }
        return rooms.order_by(*sorting.get(data["sort"], sorting["name"]))

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context["form"] = self.filter_form
        context["searched"] = self.searched
        context["pagination_label"] = "Страницы помещений"
        return context


class RoomDetailView(DataMixin, DetailView):
    model = Room
    template_name = "rooms/room_detail.html"
    context_object_name = "room"
    pk_url_kwarg = "room_id"
    slug_url_kwarg = "slug"
    slug_field = "slug"

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        estimates = self.object.estimates.select_related("user")
        user = self.request.user
        context["estimates"] = (
            estimates.filter(owner=user) if user.is_authenticated else estimates.none()
        )
        return self.get_mixin_context(
            context, title=f"Помещение: {self.object.name}")


class RoomCreateView(DataMixin, CreateView):
    http_method_names = ["get", "post"]
    model = Room
    form_class = RoomForm
    template_name = "rooms/room_form.html"
    context_object_name = "room"
    title_page = "Создание помещения"

    def form_valid(self, form):
        response = super().form_valid(form)
        messages.success(self.request, "Помещение сохранено.")
        return response


class RoomUpdateView(DataMixin, UpdateView):
    http_method_names = ["get", "post"]
    model = Room
    form_class = RoomForm
    template_name = "rooms/room_form.html"
    context_object_name = "room"
    pk_url_kwarg = "room_id"
    title_page = "Редактирование помещения"

    def form_valid(self, form):
        response = super().form_valid(form)
        messages.success(self.request, "Помещение сохранено.")
        return response
