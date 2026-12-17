"""SQLAlchemy 2.x mappings for sourced annual financial-statement facts."""
from decimal import Decimal
from sqlalchemy import CheckConstraint, Integer, Numeric, String
from sqlalchemy.orm import DeclarativeBase, Mapped, mapped_column

class Base(DeclarativeBase):
    pass

class StatementFact:
    ticker: Mapped[str] = mapped_column(String(32), primary_key=True)
    fiscal_year: Mapped[int] = mapped_column(Integer, primary_key=True)
    section: Mapped[str] = mapped_column(String(64), primary_key=True)
    line_item: Mapped[str] = mapped_column(String(128), primary_key=True)
    report_year: Mapped[int] = mapped_column(Integer, primary_key=True)
    value: Mapped[Decimal] = mapped_column(Numeric(20, 3), nullable=False)
    unit: Mapped[str] = mapped_column(String(24), nullable=False)
    presentation: Mapped[str] = mapped_column(String(64), nullable=False)
    source_kind: Mapped[str] = mapped_column(String(48), nullable=False)
    source_url: Mapped[str] = mapped_column(String(512), nullable=False)
    source_label: Mapped[str] = mapped_column(String(256), nullable=False)

    @classmethod
    def key(cls, ticker, year, section, item, report_year):
        return ticker, year, section, item, report_year

class IncomeStatement(StatementFact, Base):
    __tablename__ = "income_statement"
    __table_args__ = (CheckConstraint("report_year >= fiscal_year"),)

class BalanceSheet(StatementFact, Base):
    __tablename__ = "balance_sheet"
    __table_args__ = (CheckConstraint("report_year >= fiscal_year"),)

class CashFlowStatement(StatementFact, Base):
    __tablename__ = "cash_flow_statement"
    __table_args__ = (CheckConstraint("report_year >= fiscal_year"),)

STATEMENT_MODELS = (IncomeStatement, BalanceSheet, CashFlowStatement)
