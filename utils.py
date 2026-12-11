def input_int(prompt: str) -> int:
    while True:
        try:
            return int(input(prompt))
        except ValueError:
            print("Ошибка: введите целое число.")


def input_float(prompt: str) -> float:
    while True:
        try:
            return float(input(prompt))
        except ValueError:
            print("Ошибка: введите число.")


def input_positive_float(prompt: str) -> float:
    while True:
        value = input_float(prompt)
        if value > 0:
            return value
        print("Ошибка: число должно быть положительным.")


class DataMixin:
    """Общие заголовки и пагинация для классовых представлений Django."""

    title_page = None
    paginate_by = 5

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        return self.get_mixin_context(context)

    def get_mixin_context(self, context, **kwargs):
        if self.title_page:
            context["title"] = self.title_page
        context.update(kwargs)
        return context

    def paginate_queryset(self, queryset, page_size):
        paginator = self.get_paginator(
            queryset,
            page_size,
            allow_empty_first_page=self.get_allow_empty(),
        )
        page_obj = paginator.get_page(self.request.GET.get(self.page_kwarg))
        return paginator, page_obj, page_obj.object_list, page_obj.has_other_pages()
