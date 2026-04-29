from decimal import Decimal

from django.urls import reverse_lazy
from django.views.generic import (
    CreateView, DeleteView, DetailView, ListView, TemplateView, UpdateView,
)

from .forms import DividendForm, HoldingForm, TickerForm
from .models import Dividend, Holding, Ticker


class DashboardView(TemplateView):
    template_name = "tracker/dashboard.html"

    def get_context_data(self, **kwargs):
        ctx = super().get_context_data(**kwargs)
        holdings = list(Holding.objects.select_related("ticker"))

        total_cost = sum((h.total_cost() for h in holdings), Decimal("0"))
        market_value = sum((h.market_value() for h in holdings), Decimal("0"))
        annual_income = sum((h.annual_income() for h in holdings), Decimal("0"))
        monthly_income = annual_income / Decimal("12") if annual_income else Decimal("0")

        portfolio_yield = (
            (annual_income / market_value * Decimal("100"))
            if market_value > 0 else Decimal("0")
        )
        yield_on_cost = (
            (annual_income / total_cost * Decimal("100"))
            if total_cost > 0 else Decimal("0")
        )

        ctx.update({
            "holdings": holdings,
            "total_cost": total_cost,
            "market_value": market_value,
            "annual_income": annual_income,
            "monthly_income": monthly_income,
            "portfolio_yield": portfolio_yield,
            "yield_on_cost": yield_on_cost,
            "upcoming_dividends": Dividend.objects.select_related("ticker").order_by("pay_date")[:10],
        })
        return ctx


# -- Ticker --
class TickerListView(ListView):
    model = Ticker
    template_name = "tracker/ticker_list.html"
    context_object_name = "tickers"


class TickerDetailView(DetailView):
    model = Ticker
    template_name = "tracker/ticker_detail.html"
    context_object_name = "ticker"


class TickerCreateView(CreateView):
    model = Ticker
    form_class = TickerForm
    template_name = "tracker/ticker_form.html"
    success_url = reverse_lazy("tracker:ticker_list")


class TickerUpdateView(UpdateView):
    model = Ticker
    form_class = TickerForm
    template_name = "tracker/ticker_form.html"
    success_url = reverse_lazy("tracker:ticker_list")


class TickerDeleteView(DeleteView):
    model = Ticker
    template_name = "tracker/ticker_confirm_delete.html"
    success_url = reverse_lazy("tracker:ticker_list")


# -- Holding --
class HoldingListView(ListView):
    model = Holding
    template_name = "tracker/holding_list.html"
    context_object_name = "holdings"

    def get_queryset(self):
        return Holding.objects.select_related("ticker")


class HoldingCreateView(CreateView):
    model = Holding
    form_class = HoldingForm
    template_name = "tracker/holding_form.html"
    success_url = reverse_lazy("tracker:holding_list")


class HoldingUpdateView(UpdateView):
    model = Holding
    form_class = HoldingForm
    template_name = "tracker/holding_form.html"
    success_url = reverse_lazy("tracker:holding_list")


class HoldingDeleteView(DeleteView):
    model = Holding
    template_name = "tracker/holding_confirm_delete.html"
    success_url = reverse_lazy("tracker:holding_list")


# -- Dividend --
class DividendListView(ListView):
    model = Dividend
    template_name = "tracker/dividend_list.html"
    context_object_name = "dividends"

    def get_queryset(self):
        return Dividend.objects.select_related("ticker")


class DividendCreateView(CreateView):
    model = Dividend
    form_class = DividendForm
    template_name = "tracker/dividend_form.html"
    success_url = reverse_lazy("tracker:dividend_list")


class DividendUpdateView(UpdateView):
    model = Dividend
    form_class = DividendForm
    template_name = "tracker/dividend_form.html"
    success_url = reverse_lazy("tracker:dividend_list")


class DividendDeleteView(DeleteView):
    model = Dividend
    template_name = "tracker/dividend_confirm_delete.html"
    success_url = reverse_lazy("tracker:dividend_list")
