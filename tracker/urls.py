from django.urls import path

from . import views

app_name = "tracker"

urlpatterns = [
    path("", views.DashboardView.as_view(), name="dashboard"),

    path("tickers/", views.TickerListView.as_view(), name="ticker_list"),
    path("tickers/new/", views.TickerCreateView.as_view(), name="ticker_create"),
    path("tickers/<int:pk>/", views.TickerDetailView.as_view(), name="ticker_detail"),
    path("tickers/<int:pk>/edit/", views.TickerUpdateView.as_view(), name="ticker_update"),
    path("tickers/<int:pk>/delete/", views.TickerDeleteView.as_view(), name="ticker_delete"),

    path("holdings/", views.HoldingListView.as_view(), name="holding_list"),
    path("holdings/new/", views.HoldingCreateView.as_view(), name="holding_create"),
    path("holdings/<int:pk>/edit/", views.HoldingUpdateView.as_view(), name="holding_update"),
    path("holdings/<int:pk>/delete/", views.HoldingDeleteView.as_view(), name="holding_delete"),

    path("dividends/", views.DividendListView.as_view(), name="dividend_list"),
    path("dividends/new/", views.DividendCreateView.as_view(), name="dividend_create"),
    path("dividends/<int:pk>/edit/", views.DividendUpdateView.as_view(), name="dividend_update"),
    path("dividends/<int:pk>/delete/", views.DividendDeleteView.as_view(), name="dividend_delete"),
]
