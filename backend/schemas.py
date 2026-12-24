"""Pydantic schemas for categories and expenses."""

from datetime import date
from decimal import Decimal
from typing import Optional
from pydantic import BaseModel, Field, field_validator, model_validator


class CategoryBase(BaseModel):
    name: str = Field(min_length=1, max_length=100)

    @field_validator("name")
    @classmethod
    def name_not_blank(cls, v: str) -> str:
        if not v or not v.strip():
            raise ValueError("Category name must not be blank")
        return v.strip()


class CategoryCreate(CategoryBase):
    pass


class CategoryOut(CategoryBase):
    id: int

    model_config = {"from_attributes": True}


class ExpenseBase(BaseModel):
    title: str = Field(min_length=1, max_length=200)
    category_id: int = Field(gt=0)
    amount: Decimal = Field(gt=0, decimal_places=2)
    expense_date: date
    status: str = Field(default="Planned")
    recurring: bool = Field(default=False)
    recurrence_type: Optional[str] = Field(default=None)

    @field_validator("title")
    @classmethod
    def title_not_blank(cls, v: str) -> str:
        if not v or not v.strip():
            raise ValueError("Title must not be blank")
        return v.strip()

    @field_validator("status")
    @classmethod
    def status_valid(cls, v: str) -> str:
        if v not in ("Planned", "Paid"):
            raise ValueError("Status must be Planned or Paid")
        return v

    @model_validator(mode="after")
    def date_is_real(self) -> "ExpenseBase":
        # Pydantic's date type already rejects invalid calendar dates
        return self


class ExpenseCreate(ExpenseBase):
    pass


class ExpenseUpdate(BaseModel):
    title: Optional[str] = Field(default=None, min_length=1, max_length=200)
    category_id: Optional[int] = Field(default=None, gt=0)
    amount: Optional[Decimal] = Field(default=None, gt=0, decimal_places=2)
    expense_date: Optional[date] = None
    status: Optional[str] = None

    @field_validator("status")
    @classmethod
    def status_valid(cls, v: Optional[str]) -> Optional[str]:
        if v is not None and v not in ("Planned", "Paid"):
            raise ValueError("Status must be Planned or Paid")
        return v


class ExpenseOut(ExpenseBase):
    id: int

    model_config = {"from_attributes": True}


class BudgetBase(BaseModel):
    category_id: int = Field(gt=0)
    month: str  # YYYY-MM
    limit_amount: Decimal = Field(gt=0, decimal_places=2)


class BudgetCreate(BudgetBase):
    pass


class BudgetOut(BudgetBase):
    id: int

    model_config = {"from_attributes": True}

