from django.contrib import admin
from django.utils.html import format_html

from menu.services import sync_new_branch_menu, sync_new_dish_to_branches

from .models import Branch, BranchMenuItem, Dish


class BranchMenuItemInline(admin.TabularInline):
    # Позволяет управлять меню внутри карточки филиала
    model = BranchMenuItem
    extra = 0
    autocomplete_fields = ["dish"]


@admin.register(Branch)
class BranchAdmin(admin.ModelAdmin):
    list_display = (
        "name",
        "address",
        "evening_discount_active",
        "discount_start_time",
        "discount_end_time",
        "discount_percent",
    )
    list_editable = ("evening_discount_active", "discount_percent")
    inlines = [BranchMenuItemInline]

    def save_model(self, request, obj: Branch, form, change: bool) -> None:
        super().save_model(request, obj, form, change)
        if not change:  # Если это создание нового филиала
            added_count = sync_new_branch_menu(obj)
            if added_count:
                self.message_user(
                    request,
                    f"В меню нового филиала автоматически добавлено блюд: {added_count}",
                )


@admin.register(Dish)
class DishAdmin(admin.ModelAdmin):
    list_display = (
        "photo_preview",
        "title",
        "category",
        "price",
        "weight_grams",
        "calories",
        "has_embedding",
    )
    list_filter = ("category",)
    search_fields = ("title", "ingredients")
    readonly_fields = ("embedding", "created_at", "updated_at")

    @admin.display(description="Фото")
    def photo_preview(self, obj: Dish) -> str:
        if obj.photo:
            return format_html(
                '<img src="{}" style="width: 50px; height: 50px; object-fit: cover; border-radius: 6px;" />',
                obj.photo.url,
            )
        return "—"

    @admin.display(boolean=True, description="AI-вектор")
    def has_embedding(self, obj: Dish) -> bool:
        return obj.embedding is not None

    def save_model(self, request, obj: Dish, form, change: bool) -> None:
        super().save_model(request, obj, form, change)
        if not change:  # Если добавлено новое блюдо
            branches_count = sync_new_dish_to_branches(obj)
            if branches_count:
                self.message_user(
                    request,
                    f"Блюдо автоматически добавлено в меню филиалов: {branches_count}",
                )


@admin.register(BranchMenuItem)
class BranchMenuItemAdmin(admin.ModelAdmin):
    # Главный экран для менеджера точки: быстрое управление стоп-листом
    list_display = ("branch", "dish", "get_price", "is_available", "updated_at")
    list_filter = ("branch", "is_available", "dish__category")
    list_editable = ("is_available",)  # Галочку стоп-листа можно снимать прямо в списке
    search_fields = ("dish__title", "branch__name")
    list_select_related = ("branch", "dish")  # Защита от проблемы N+1 в админке

    @admin.display(description="Цена", ordering="dish__price")
    def get_price(self, obj: BranchMenuItem) -> str:
        return f"{obj.dish.price} ₽"
