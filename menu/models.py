from datetime import time

from django.db import models
from pgvector.django import VectorField


class Branch(models.Model):
    name = models.CharField("Название филиала", max_length=120)
    address = models.CharField("Адрес", max_length=255)

    evening_discount_active = models.BooleanField("Вечерняя скидка активна", default=True)
    discount_start_time = models.TimeField("Время начала скидки", default=time(20, 0))
    discount_end_time = models.TimeField("Время окончания скидки", default=time(22, 0))
    discount_percent = models.PositiveSmallIntegerField("Процент скидки (%)", default=30)

    class Meta:
        verbose_name = "Филиал"
        verbose_name_plural = "Филиалы"

    def __str__(self) -> str:
        return self.name


class Dish(models.Model):
    class Category(models.TextChoices):
        SOUPS = "soups", "Супы"
        MAINS = "mains", "Горячее"
        GARNISH = "garnish", "Гарниры"
        SALADS = "salads", "Салаты"
        BAKERY = "bakery", "Выпечка"
        DRINKS = "drinks", "Напитки"
        PANCAKE = "pancake", "Блины"

    title = models.CharField("Название блюда", max_length=150)
    category = models.CharField(
        "Категория",
        max_length=20,
        choices=Category.choices,
        default=Category.MAINS,
    )
    ingredients = models.TextField("Состав")
    photo = models.ImageField("Фото блюда", upload_to="dishes/%Y/%m/", blank=True, null=True)
    price = models.DecimalField("Цена (₽)", max_digits=8, decimal_places=2)
    weight_grams = models.PositiveIntegerField("Вес порции (г)")

    # КБЖУ на порцию
    calories = models.FloatField("Калории (ккал)")
    proteins = models.FloatField("Белки (г)")
    fats = models.FloatField("Жиры (г)")
    carbs = models.FloatField("Углеводы (г)")

    # Теги храним в JSONB (удобно фильтровать в PostgreSQL)
    allergens = models.JSONField("Аллергены", default=list, blank=True)
    diets = models.JSONField("Подходит для диет", default=list, blank=True)

    # Вектор для семантического RAG-поиска ИИ-консультантом
    embedding = VectorField(dimensions=256, blank=True, null=True)

    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        verbose_name = "Блюдо"
        verbose_name_plural = "Блюда"
        ordering = ["category", "title"]

    def __str__(self) -> str:
        return f"{self.title} ({self.price} ₽)"


class BranchMenuItem(models.Model):
    branch = models.ForeignKey(
        Branch,
        on_delete=models.CASCADE,
        related_name="menu_items",
        verbose_name="Филиал",
    )
    dish = models.ForeignKey(
        Dish,
        on_delete=models.CASCADE,
        related_name="branch_items",
        verbose_name="Блюдо",
    )
    is_available = models.BooleanField("В наличии (не в стоп-листе)", default=True)
    updated_at = models.DateTimeField("Обновлено", auto_now=True)

    class Meta:
        verbose_name = "Позиция меню филиала"
        verbose_name_plural = "Меню и стоп-листы филиалов"
        constraints = [
            models.UniqueConstraint(
                fields=["branch", "dish"],
                name="unique_dish_per_branch",
            )
        ]

    def __str__(self) -> str:
        status = "В наличии" if self.is_available else "СТОП"
        return f"{self.branch.name} — {self.dish.title} [{status}]"
