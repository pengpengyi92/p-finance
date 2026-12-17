"""PFinance: evidence-preserving quarterly fundamental factor research."""
from .db import FinancialDatabase
from .margin import Margin
from .analysis import time_series, cross_section, rank_factors, plot_series, revenue_growth

__all__ = ["FinancialDatabase", "Margin", "time_series", "cross_section", "rank_factors", "plot_series", "revenue_growth"]
