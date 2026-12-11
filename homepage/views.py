from django.http import HttpResponse
from django.views.generic import TemplateView

from utils import DataMixin


class HomePageView(DataMixin, TemplateView):
    template_name = "homepage/index.html"
    title_page = "Главная"


def page_not_found(request, exception):
    """Обработчик ошибки 404."""
    content = (
        "<h1 class=\"text-danger\">404 – страница не найдена</h1>\n"
        "<p>Проверьте адрес или вернитесь на главную.</p>\n"
        "<a href=\"/\" class=\"btn btn-primary\">На главную</a>\n"
    )
    return HttpResponse(content, status=404)
