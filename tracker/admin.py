from django.contrib import admin

from .models import Dividend, Holding, Ticker


@admin.register(Ticker)
class TickerAdmin(admin.ModelAdmin):
    list_display = ("symbol", "name", "current_price", "updated_at")
    search_fields = ("symbol", "name")
    ordering = ("symbol",)


@admin.register(Holding)
class HoldingAdmin(admin.ModelAdmin):
    list_display = ("ticker", "shares", "cost_basis", "purchase_date")
    list_filter = ("ticker",)
    autocomplete_fields = ("ticker",)
    date_hierarchy = "purchase_date"


@admin.register(Dividend)
class DividendAdmin(admin.ModelAdmin):
    list_display = ("ticker", "amount_per_share", "frequency", "ex_date", "pay_date")
    list_filter = ("frequency", "ticker")
    autocomplete_fields = ("ticker",)
    date_hierarchy = "pay_date"
