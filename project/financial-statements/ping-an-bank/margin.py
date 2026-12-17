"""Bank income and cash-flow margin factors backed by the stated accounting facts."""
from decimal import Decimal
from typing import Mapping

class Margin:
    """Compute descriptive ratios; undefined ratios are None, never imputed zero.

    row is one annual_financial_metrics source row, or an equivalent mapping.
    This class deliberately does NOT proxy gross margin or NIM.
    """
    def __init__(self, row: Mapping):
        self.row = row

    @staticmethod
    def ratio(numerator, denominator):
        if numerator is None or denominator is None or denominator == 0:
            return None
        return Decimal(str(numerator)) / Decimal(str(denominator))

    def _of_revenue(self, name, sign=1):
        value = self.row.get(name)
        return self.ratio(None if value is None else value*sign, self.row.get("revenue"))

    def calculate(self):
        specs = {
            "net_interest_income_share": ("net_interest_income", 1),
            "net_fee_income_share": ("net_fee_commission_income", 1),
            "cost_to_income_ratio": ("business_admin_expense", -1),
            "operating_expense_ratio_before_impairment": ("operating_expense", -1),
            "pre_impairment_margin": ("pre_impairment_operating_profit", 1),
            "impairment_to_revenue_ratio": ("all_impairment_losses", -1),
            "operating_profit_margin": ("operating_profit", 1),
            "pretax_margin": ("profit_before_tax", 1),
            "net_profit_margin": ("net_profit", 1),
            "cash_flow_margin_descriptive": ("cfo", 1),
        }
        return {label: self._of_revenue(field, sign) for label,(field,sign) in specs.items()}
