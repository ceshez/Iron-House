from pydantic import BaseModel, EmailStr, Field
from typing import Optional, List
from datetime import date, datetime
from enum import Enum

# Enums client-side
class Role(str, Enum):
    ADMIN = "ADMIN"
    INSTRUCTOR = "INSTRUCTOR"
    SOCIO = "SOCIO"
    RECEPCION = "RECEPCION"


class BillingCycle(str, Enum):
    monthly = "monthly"
    annual = "annual"


class MembershipStatus(str, Enum):
    active = "active"
    paused = "paused"
    canceled = "canceled"
    expired = "expired"


class PaymentStatus(str, Enum):
    pending = "pending"
    paid = "paid"
    failed = "failed"
    refunded = "refunded"
    overdue = "overdue"


class InvoiceStatus(str, Enum):
    draft = "draft"
    issued = "issued"
    paid = "paid"
    cancelled = "cancelled"
    overdue = "overdue"


class NotifyChannel(str, Enum):
    email = "email"
    sms = "sms"
    push = "push"
    whatsapp = "whatsapp"

# Users
class UserCreate(BaseModel):
    full_name: str
    email: EmailStr
    phone: Optional[str] = None
    role: Role = Role.SOCIO


class UserUpdate(BaseModel):
    full_name: Optional[str] = None
    phone: Optional[str] = None
    is_active: Optional[bool] = None
    role: Optional[Role] = None


class UserOut(BaseModel):
    id: int
    full_name: str
    email: EmailStr
    phone: Optional[str]
    role: Role
    is_active: bool
    created_at: datetime
    class Config:
        from_attributes = True

# Plans
class PlanCreate(BaseModel):
    name: str
    description: Optional[str] = None
    price_cents: int
    currency: str = "CRC"
    billing: BillingCycle
    features: dict = Field(default_factory=dict)


class PlanOut(BaseModel):
    id: int
    name: str
    description: Optional[str]
    price_cents: int
    currency: str
    billing: BillingCycle
    features: dict
    is_active: bool
    created_at: datetime
    class Config:
        from_attributes = True

# Memberships
class MembershipCreate(BaseModel):
    member_id: int
    plan_id: int
    start_date: date
    end_date: date
    auto_renew: bool = True


class MembershipOut(BaseModel):
    id: int
    member_id: int
    plan_id: int
    start_date: date
    end_date: date
    status: MembershipStatus
    auto_renew: bool
    created_at: datetime
    class Config:
        from_attributes = True

# Payments and Invoices
class PaymentCreate(BaseModel):
    member_id: int
    amount_cents: int
    currency: str = "CRC"
    method: str = "mock"


class PaymentOut(BaseModel):
    id: int
    member_id: int
    amount_cents: int
    currency: str
    method: str
    status: PaymentStatus
    external_id: Optional[str]
    created_at: datetime
    paid_at: Optional[datetime]
    class Config:
        from_attributes = True


class InvoiceCreate(BaseModel):
    member_id: int
    payment_id: Optional[int] = None
    subtotal_cents: int
    tax_cents: int = 0
    total_cents: int
    currency: str = "CRC"
    due_date: Optional[date] = None


class InvoiceOut(BaseModel):
    id: int
    member_id: int
    payment_id: Optional[int]
    number: Optional[str]
    status: InvoiceStatus
    subtotal_cents: int
    tax_cents: int
    total_cents: int
    currency: str
    issued_at: Optional[datetime]
    due_date: Optional[date]
    pdf_url: Optional[str]
    meta: dict
    class Config:
        from_attributes = True

# Evaluations
class EvaluationMetricIn(BaseModel):
    metric: str
    value: float
    unit: str


class EvaluationCreate(BaseModel):
    member_id: int
    evaluator_id: Optional[int] = None
    eval_date: Optional[date] = None
    notes: Optional[str] = None
    metrics: List[EvaluationMetricIn] = []


class EvaluationMetricOut(BaseModel):
    id: int
    metric: str
    value: float
    unit: str
    class Config:
        from_attributes = True


class EvaluationOut(BaseModel):
    id: int
    member_id: int
    evaluator_id: Optional[int]
    eval_date: date
    notes: Optional[str]
    metrics: List[EvaluationMetricOut] = []
    class Config:
        from_attributes = True

# Segments & Notifications
class SegmentCreate(BaseModel):
    name: str
    description: Optional[str] = None
    filter: dict = Field(default_factory=dict)


class SegmentOut(BaseModel):
    id: int
    name: str
    description: Optional[str]
    filter: dict
    class Config:
        from_attributes = True


class NotificationCreate(BaseModel):
    member_id: Optional[int] = None
    segment_id: Optional[int] = None
    channel: NotifyChannel
    subject: Optional[str] = None
    body: Optional[str] = None
    payload: dict = Field(default_factory=dict)
    scheduled_for: Optional[datetime] = None


class NotificationOut(BaseModel):
    id: int
    member_id: Optional[int]
    segment_id: Optional[int]
    channel: NotifyChannel
    subject: Optional[str]
    body: Optional[str]
    payload: dict
    scheduled_for: Optional[datetime]
    sent_at: Optional[datetime]
    class Config:
        from_attributes = True