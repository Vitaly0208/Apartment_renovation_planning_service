from django.contrib import messages
from django.contrib.auth.decorators import login_required, permission_required
from django.contrib.auth.mixins import LoginRequiredMixin
from django.db import transaction
from django.db.models import Avg, Count, F, Max, Min, Q, Sum
from django.shortcuts import get_object_or_404, redirect, render
from django.urls import reverse
from django.views.decorators.http import require_POST
from django.views.generic import CreateView, DetailView, ListView, UpdateView

from rooms.models import Room
from utils import DataMixin
from .forms import EstimateFilterForm, EstimateForm
from .models import Estimate, Material, User


class OwnedEstimateMixin(LoginRequiredMixin):
    def get_queryset(self):
        return super().get_queryset().filter(owner=self.request.user)


class EstimateListView(OwnedEstimateMixin, DataMixin, ListView):
    model = Estimate
    template_name = "estimates/estimate_list.html"
    context_object_name = "estimates"
    title_page = "Сметы"

    def get_queryset(self):
        self.filter_form = EstimateFilterForm(self.request.GET or None)
        estimates = super().get_queryset()
        if not self.filter_form.is_bound:
            return self._list_values(estimates.order_by("pk"))
        if not self.filter_form.is_valid():
            return self._list_values(estimates.none())

        data = self.filter_form.cleaned_data
        if data["date"]:
            estimates = estimates.for_date(data["date"])
        status_methods = {
            Estimate.Status.ACTIVE: "active",
            Estimate.Status.CANCELLED: "cancelled",
            Estimate.Status.COMPLETED: "completed",
        }
        if data["status"] in status_methods:
            estimates = getattr(estimates, status_methods[data["status"]])()
        elif data["status"]:
            estimates = estimates.filter(status=data["status"])
        if data["room"]:
            estimates = estimates.filter(room=data["room"])
        if data["min_total"] is not None:
            estimates = estimates.filter(total__gte=data["min_total"])
        if data["max_total"] is not None:
            estimates = estimates.filter(total__lte=data["max_total"])
        if data["paid_only"]:
            estimates = estimates.exclude(total=0)
        if data["q"]:
            estimates = estimates.filter(
                Q(room__name__icontains=data["q"])
                | Q(user__name__icontains=data["q"])
                | Q(user__email__icontains=data["q"]))

        sort_fields = {
            "id": "pk",
            "total": "total",
            "-total": "-total",
            "room": "room__name",
        }
        estimates = estimates.order_by(sort_fields.get(data["sort"], "pk"), "pk")
        return self._list_values(estimates)

    @staticmethod
    def _list_values(queryset):
        return queryset.values(
            "id", "materials_cost", "works_cost", "total", "status",
            "estimate_date",
        ).annotate(room_name=F("room__name"), user_name=F("user__name"))

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context["form"] = self.filter_form
        context["status_labels"] = dict(Estimate.Status.choices)
        context["pagination_label"] = "Страницы смет"
        return context


class EstimateDetailView(OwnedEstimateMixin, DataMixin, DetailView):
    model = Estimate
    template_name = "estimates/estimate_detail.html"
    context_object_name = "estimate"
    pk_url_kwarg = "estimate_id"

    def get_queryset(self):
        return super().get_queryset().select_related(
            "room", "user").prefetch_related("materials")

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        return self.get_mixin_context(
            context, title=f"Смета №{self.object.pk}")


class EstimateCreateView(LoginRequiredMixin, DataMixin, CreateView):
    http_method_names = ["get", "post"]
    model = Estimate
    form_class = EstimateForm
    template_name = "estimates/estimate_form.html"
    context_object_name = "estimate"
    title_page = "Создание сметы"

    def get_success_url(self):
        return reverse("estimates:estimate_detail",
                       kwargs={"estimate_id": self.object.pk})

    def form_valid(self, form):
        form.instance.owner = self.request.user
        with transaction.atomic():
            response = super().form_valid(form)
        messages.success(self.request, "Смета создана.")
        return response


class EstimateUpdateView(OwnedEstimateMixin, DataMixin, UpdateView):
    http_method_names = ["get", "post"]
    model = Estimate
    form_class = EstimateForm
    template_name = "estimates/estimate_form.html"
    context_object_name = "estimate"
    pk_url_kwarg = "estimate_id"
    title_page = "Редактирование сметы"

    def get_success_url(self):
        return reverse("estimates:estimate_detail",
                       kwargs={"estimate_id": self.object.pk})

    def form_valid(self, form):
        with transaction.atomic():
            response = super().form_valid(form)
        messages.success(self.request, "Смета обновлена.")
        return response


@login_required
@require_POST
def estimate_cancel(request, estimate_id):
    estimate = get_object_or_404(Estimate, pk=estimate_id, owner=request.user)
    updated = Estimate.objects.filter(pk=estimate.pk, owner=request.user).exclude(
        status__in=(Estimate.Status.CANCELLED, Estimate.Status.COMPLETED),
    ).update(status=Estimate.Status.CANCELLED)
    if updated:
        messages.success(request, "Смета отменена. Данные и материалы сохранены.")
    else:
        messages.info(request, "Статус сметы не изменён.")
    return redirect("estimates:estimate_detail", estimate_id=estimate.pk)


@login_required
@permission_required("estimates.view_statistics", raise_exception=True)
def statistics(request):
    stats = User.objects.annotate(
        user_name=F("name"), estimates_count=Count("estimates"),
        total_spent=Sum("estimates__total", default=0),
        avg_cost=Avg("estimates__total", default=0),
    ).order_by("-total_spent", "name", "pk")
    summary = Estimate.objects.aggregate(
        count=Count("pk"),
        draft=Count("pk", filter=Q(status=Estimate.Status.DRAFT)),
        active=Count("pk", filter=Q(status=Estimate.Status.ACTIVE)),
        cancelled=Count("pk", filter=Q(status=Estimate.Status.CANCELLED)),
        completed=Count("pk", filter=Q(status=Estimate.Status.COMPLETED)),
        total_sum=Sum("total", default=0),
        average=Avg("total", default=0), minimum=Min("total"), maximum=Max("total"),
    )
    rooms = Room.objects.annotate(
        estimates_count=Count("estimates"),
        total_spent=Sum("estimates__total", default=0),
    ).order_by("-total_spent", "pk")
    materials = Material.objects.annotate(
        estimates_count=Count("estimates"),
    ).order_by("-estimates_count", "name", "pk")
    return render(request, "estimates/statistics.html", {
        "stats": stats, "summary": summary, "room_stats": rooms,
        "material_stats": materials,
    })
