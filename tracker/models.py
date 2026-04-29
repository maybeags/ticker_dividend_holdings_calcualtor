from decimal import Decimal

from django.core.validators import MinValueValidator
from django.db import models
from django.db.models import Sum
from django.urls import reverse


FREQUENCY_PER_YEAR = {
    "monthly": 12,
    "quarterly": 4,
    "semi_annual": 2,
    "annual": 1,
}


class Ticker(models.Model):
    symbol = models.CharField(max_length=16, unique=True)
    name = models.CharField(max_length=128, blank=True)
    current_price = models.DecimalField(
        max_digits=12, decimal_places=4, default=Decimal("0"),
        validators=[MinValueValidator(Decimal("0"))],
    )
    notes = models.TextField(blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ["symbol"]

    def save(self, *args, **kwargs):
        self.symbol = self.symbol.upper().strip()
        super().save(*args, **kwargs)

    def __str__(self):
        return self.symbol

    def get_absolute_url(self):
        return reverse("tracker:ticker_detail", args=[self.pk])

    def latest_dividend(self):
        return self.dividends.order_by("-pay_date").first()

    def annual_dividend_per_share(self) -> Decimal:
        latest = self.latest_dividend()
        if not latest:
            return Decimal("0")
        return latest.amount_per_share * FREQUENCY_PER_YEAR[latest.frequency]

    def current_yield(self) -> Decimal:
        if self.current_price and self.current_price > 0:
            return (self.annual_dividend_per_share() / self.current_price) * Decimal("100")
        return Decimal("0")

    def total_shares(self) -> Decimal:
        agg = self.holdings.aggregate(total=Sum("shares"))
        return agg["total"] or Decimal("0")


class Holding(models.Model):
    ticker = models.ForeignKey(
        Ticker, on_delete=models.CASCADE, related_name="holdings"
    )
    shares = models.DecimalField(
        max_digits=14, decimal_places=4,
        validators=[MinValueValidator(Decimal("0.0001"))],
    )
    cost_basis = models.DecimalField(
        max_digits=12, decimal_places=4,
        help_text="Average purchase price per share",
        validators=[MinValueValidator(Decimal("0"))],
    )
    purchase_date = models.DateField()
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-purchase_date", "-id"]

    def __str__(self):
        return f"{self.shares} {self.ticker.symbol} @ {self.cost_basis}"

    def get_absolute_url(self):
        return reverse("tracker:holding_list")

    def total_cost(self) -> Decimal:
        return self.shares * self.cost_basis

    def market_value(self) -> Decimal:
        return self.shares * self.ticker.current_price

    def annual_income(self) -> Decimal:
        return self.shares * self.ticker.annual_dividend_per_share()

    def monthly_income(self) -> Decimal:
        return self.annual_income() / Decimal("12")

    def yield_on_cost(self) -> Decimal:
        if self.cost_basis and self.cost_basis > 0:
            return (
                self.ticker.annual_dividend_per_share() / self.cost_basis
            ) * Decimal("100")
        return Decimal("0")


class Dividend(models.Model):
    FREQUENCY_CHOICES = [
        ("monthly", "Monthly"),
        ("quarterly", "Quarterly"),
        ("semi_annual", "Semi-Annual"),
        ("annual", "Annual"),
    ]

    ticker = models.ForeignKey(
        Ticker, on_delete=models.CASCADE, related_name="dividends"
    )
    amount_per_share = models.DecimalField(
        max_digits=10, decimal_places=4,
        validators=[MinValueValidator(Decimal("0"))],
    )
    ex_date = models.DateField(help_text="Ex-dividend date")
    pay_date = models.DateField(help_text="Payment date")
    frequency = models.CharField(
        max_length=16, choices=FREQUENCY_CHOICES, default="quarterly"
    )
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-pay_date", "-id"]

    def __str__(self):
        return f"{self.ticker.symbol} {self.amount_per_share} ({self.pay_date})"

    def get_absolute_url(self):
        return reverse("tracker:dividend_list")

    def annualized(self) -> Decimal:
        return self.amount_per_share * FREQUENCY_PER_YEAR[self.frequency]
