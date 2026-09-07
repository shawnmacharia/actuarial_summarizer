import re
from typing import Optional

from pydantic import BaseModel, Field, field_validator


class FinancialMetrics(BaseModel):
    """Silver-layer data contract for extracted financial metrics."""

    company_name: Optional[str] = Field(default=None, description="The full legal name of the entity or company.")
    reporting_year: Optional[int] = Field(default=None, description="The fiscal year associated with the financial numbers.")
    fiscal_period: Optional[str] = Field(default=None, description="Fiscal period designation such as FY, Q1, or Q3.")
    currency: Optional[str] = Field(default="USD", description="ISO 3-letter currency code.")
    scale: Optional[str] = Field(default="units", description="Denomination scale: units, thousands, millions, or billions.")
    revenue: Optional[float] = Field(default=None, description="Total revenue, net sales, or top-line turnover.")
    gross_profit: Optional[float] = Field(default=None, description="Gross profit before operating expenses.")
    operating_expenses: Optional[float] = Field(default=None, description="Total operating expenses.")
    ebitda: Optional[float] = Field(default=None, description="Earnings before interest, taxes, depreciation, and amortization.")
    net_income: Optional[float] = Field(default=None, description="Net profit, net income, or bottom-line earnings.")
    operating_margin: Optional[float] = Field(default=None, description="Operating margin as a decimal ratio.")
    net_margin: Optional[float] = Field(default=None, description="Net profit margin as a decimal ratio.")

    @field_validator("operating_margin", "net_margin", mode="before")
    @classmethod
    def parse_percentage(cls, value):
        if value is None:
            return None
        if isinstance(value, str):
            cleaned = value.strip().replace("%", "").replace(",", "")
            if not cleaned:
                return None
            value = float(cleaned)
        value = float(value)
        return value / 100.0 if abs(value) > 1.0 else value

    @field_validator("revenue", "gross_profit", "operating_expenses", "ebitda", "net_income", mode="before")
    @classmethod
    def clean_numeric_values(cls, value):
        if value is None:
            return None
        if isinstance(value, str):
            cleaned_value = value.strip()
            is_negative = bool(re.match(r"^\(.*\)$", cleaned_value))
            cleaned = re.sub(r"[^\d.]", "", cleaned_value)
            if not cleaned:
                return None
            number = float(cleaned)
            return -number if is_negative else number
        return float(value)
