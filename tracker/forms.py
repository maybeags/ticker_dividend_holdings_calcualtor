from django import forms

from .models import Dividend, Holding, Ticker


def _bootstrap(fields):
    for f in fields.values():
        widget = f.widget
        css = widget.attrs.get("class", "")
        if isinstance(widget, (forms.Select, forms.SelectMultiple)):
            widget.attrs["class"] = (css + " form-select").strip()
        elif isinstance(widget, forms.CheckboxInput):
            widget.attrs["class"] = (css + " form-check-input").strip()
        else:
            widget.attrs["class"] = (css + " form-control").strip()


class TickerForm(forms.ModelForm):
    class Meta:
        model = Ticker
        fields = ["symbol", "name", "current_price", "notes"]
        widgets = {
            "notes": forms.Textarea(attrs={"rows": 3}),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        _bootstrap(self.fields)


class HoldingForm(forms.ModelForm):
    class Meta:
        model = Holding
        fields = ["ticker", "shares", "cost_basis", "purchase_date"]
        widgets = {
            "purchase_date": forms.DateInput(attrs={"type": "date"}),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        _bootstrap(self.fields)


class DividendForm(forms.ModelForm):
    class Meta:
        model = Dividend
        fields = ["ticker", "amount_per_share", "ex_date", "pay_date", "frequency"]
        widgets = {
            "ex_date": forms.DateInput(attrs={"type": "date"}),
            "pay_date": forms.DateInput(attrs={"type": "date"}),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        _bootstrap(self.fields)

    def clean(self):
        cleaned = super().clean()
        ex_date = cleaned.get("ex_date")
        pay_date = cleaned.get("pay_date")
        if ex_date and pay_date and pay_date < ex_date:
            self.add_error("pay_date", "Pay date cannot be before ex-dividend date.")
        return cleaned
