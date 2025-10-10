from sqlalchemy import (Column, Integer, String, Enum, Boolean, DateTime, Date, ForeignKey, Numeric, JSON
)
from sqlalchemy import Enum as SAEnum, String, Integer, Date, DateTime, Boolean, ForeignKey, JSON
from sqlalchemy.orm import relationship, mapped_column, Mapped
from datetime import date, datetime, timezone
from enum import Enum as PyEnum
from .database import Base
from typing import Optional
class Role(PyEnum):
	ADMIN = "ADMIN"
	INSTRUCTOR = "INSTRUCTOR"
	SOCIO = "SOCIO"
	RECEPCION = "RECEPCION"


class BillingCycle(PyEnum):
	monthly = "monthly"
	annual = "annual"


class MembershipStatus(PyEnum):
	active = "active"
	paused = "paused"
	canceled = "canceled"
	expired = "expired"


class PaymentStatus(PyEnum):
	pending = "pending"
	paid = "paid"
	failed = "failed"
	refunded = "refunded"
	overdue = "overdue"


class InvoiceStatus(PyEnum):
	draft = "draft"
	issued = "issued"
	paid = "paid"
	cancelled = "cancelled"
	overdue = "overdue"


class User(Base):
    __tablename__ = "users"
    id = Column(Integer, primary_key=True, index=True)
    full_name = Column(String, nullable=False)
    email = Column(String, unique=True, index=True, nullable=False)
    phone = Column(String)
    role = Column(Enum(Role), nullable=False, default=Role.SOCIO)
    is_active = Column(Boolean, nullable=False, default=True)
    created_at = Column(DateTime, default=datetime.now(timezone.utc), nullable=False)

    memberships = relationship("Membership", back_populates="member")
    payments = relationship("Payment", back_populates="member")
    invoices = relationship("Invoice", back_populates="member")
    evaluations_received = relationship("Evaluation", back_populates="member", foreign_keys="Evaluation.member_id")
    evaluations_made = relationship("Evaluation", back_populates="evaluator", foreign_keys="Evaluation.evaluator_id")
# === Planes y membresías ===
class Plan(Base):
    __tablename__ = "plans"
    id = Column(Integer, primary_key=True)
    name = Column(String, nullable=False)
    description = Column(String)
    price_cents = Column(Integer, nullable=False)
    currency = Column(String(3), nullable=False, default="CRC")
    billing = Column(Enum(BillingCycle), nullable=False)
    features = Column(JSON, nullable=False, default={})
    is_active = Column(Boolean, nullable=False, default=True)
    created_at = Column(DateTime, default=datetime.now(timezone.utc), nullable=False)
    memberships = relationship("Membership", back_populates="plan")


class Membership(Base):
    __tablename__ = "memberships"

    id: Mapped[int] = mapped_column(primary_key=True)
    member_id: Mapped[int] = mapped_column(ForeignKey("users.id", ondelete="CASCADE"))
    plan_id: Mapped[int] = mapped_column(ForeignKey("plans.id"))
    start_date: Mapped[date] = mapped_column(Date, nullable=False)
    end_date: Mapped[date] = mapped_column(Date, nullable=False)
    status: Mapped[MembershipStatus] = mapped_column(
        SAEnum(MembershipStatus), nullable=False, default=MembershipStatus.active
    )
    auto_renew: Mapped[bool] = mapped_column(Boolean, default=True, nullable=False)
    created_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.now(timezone.utc), nullable=False)

    member: Mapped["User"] = relationship("User", back_populates="memberships")
    plan: Mapped["Plan"] = relationship("Plan", back_populates="memberships")


# === Pagos simulados e invoices ===
class Payment(Base):
    __tablename__ = "payments"

    id: Mapped[int] = mapped_column(primary_key=True)
    member_id: Mapped[int] = mapped_column(ForeignKey("users.id", ondelete="CASCADE"))
    amount_cents: Mapped[int] = mapped_column(nullable=False)
    currency: Mapped[str] = mapped_column(String(3), default="CRC")
    method: Mapped[str] = mapped_column(String)
    status: Mapped[PaymentStatus] = mapped_column(Enum(PaymentStatus), default=PaymentStatus.pending, nullable=False)
    external_id: Mapped[str] = mapped_column(nullable=True)
    created_at: Mapped[datetime] = mapped_column(default=datetime.now(timezone.utc), nullable=False)
    paid_at: Mapped[datetime] = mapped_column(nullable=True)

    member: Mapped["User"] = relationship("User", back_populates="payments")
    invoice: Mapped["Invoice | None"] = relationship("Invoice", back_populates="payment", uselist=False)


class Invoice(Base):
    __tablename__ = "invoices"
    id = Column(Integer, primary_key=True)
    member_id = Column(Integer, ForeignKey("users.id", ondelete="CASCADE"), nullable=False)
    payment_id = Column(Integer, ForeignKey("payments.id"))
    number = Column(String, unique=True)
    status = Column(Enum(InvoiceStatus), nullable=False, default=InvoiceStatus.draft)
    subtotal_cents = Column(Integer, nullable=False)
    tax_cents = Column(Integer, nullable=False, default=0)
    total_cents = Column(Integer, nullable=False)
    currency = Column(String(3), nullable=False, default="CRC")
    issued_at = Column(DateTime)
    due_date = Column(Date)
    pdf_url = Column(String)
    meta = Column(JSON, nullable=False, default={})

    member = relationship("User", back_populates="invoices")
    payment = relationship("Payment", back_populates="invoice")

# === Evaluaciones físicas ===
class Evaluation(Base):
    __tablename__ = "evaluations"
    id = Column(Integer, primary_key=True)
    member_id = Column(Integer, ForeignKey("users.id", ondelete="CASCADE"), nullable=False)
    evaluator_id = Column(Integer, ForeignKey("users.id"))
    eval_date = Column(Date, nullable=False, default=lambda: datetime.now(timezone.utc).date())
    notes = Column(String)

    member = relationship("User", back_populates="evaluations_received", foreign_keys=[member_id])
    evaluator = relationship("User", back_populates="evaluations_made", foreign_keys=[evaluator_id])
    metrics = relationship("EvaluationMetric", back_populates="evaluation", cascade="all, delete-orphan")


class EvaluationMetric(Base):
    __tablename__ = "evaluation_metrics"
    id = Column(Integer, primary_key=True)
    evaluation_id = Column(Integer, ForeignKey("evaluations.id", ondelete="CASCADE"), nullable=False)
    metric = Column(String, nullable=False) # 'weight','body_fat','bmi','squat_1rm'
    value = Column(Numeric(10, 2), nullable=False)
    unit = Column(String, nullable=False) # 'kg','%','bpm'

    evaluation = relationship("Evaluation", back_populates="metrics")


# === Segmentos y notificaciones (simples) ===
class Segment(Base):
    __tablename__ = "segments"
    id = Column(Integer, primary_key=True)
    name = Column(String, unique=True, nullable=False)
    description = Column(String)
    filter = Column(JSON, nullable=False, default={}) # reglas simples
    created_at = Column(DateTime, default=datetime.now(timezone.utc), nullable=False) 


class NotifyChannel(PyEnum):
    email = "email"
    sms = "sms"
    push = "push"
    whatsapp = "whatsapp"


class Notification(Base):
    __tablename__ = "notifications"

    id: Mapped[int] = mapped_column(primary_key=True)
    member_id: Mapped[Optional[int]] = mapped_column(ForeignKey("users.id", ondelete="CASCADE"), nullable=True)
    segment_id: Mapped[Optional[int]] = mapped_column(ForeignKey("segments.id", ondelete="SET NULL"), nullable=True)

    channel: Mapped[NotifyChannel] = mapped_column(SAEnum(NotifyChannel), nullable=False)
    subject: Mapped[Optional[str]] = mapped_column(String, nullable=True)
    body: Mapped[Optional[str]] = mapped_column(String, nullable=True)
    payload: Mapped[dict] = mapped_column(JSON, default=dict, nullable=False)

    scheduled_for: Mapped[Optional[datetime]] = mapped_column(DateTime, nullable=True)
    sent_at: Mapped[Optional[datetime]] = mapped_column(DateTime, nullable=True)
    # (relaciones opcionales si las necesitas)
    member: Mapped["User"] = relationship("User")
    segment: Mapped["Segment"] = relationship("Segment")