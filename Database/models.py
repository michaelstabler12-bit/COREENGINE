
from datetime import datetime, timezone

from sqlalchemy import (
    Column,
    Integer,
    String,
    Boolean,
    DateTime,
    ForeignKey,
    Text,
    Index
)

from sqlalchemy.orm import relationship

from database.connection import Base


def utc_now():
    return datetime.now(timezone.utc)


class Company(Base):

    __tablename__ = "companies"

    id = Column(Integer, primary_key=True, index=True)

    company_code = Column(
        String(100),
        unique=True,
        nullable=False,
        index=True
    )

    name = Column(String(255), nullable=False)

    industry = Column(String(100), nullable=False)

    status = Column(
        String(30),
        default="pending",
        nullable=False
    )

    currency = Column(String(10), default="USD")

    created_at = Column(
        DateTime(timezone=True),
        default=utc_now
    )

    updated_at = Column(
        DateTime(timezone=True),
        default=utc_now,
        onupdate=utc_now
    )

    customers = relationship(
        "Customer",
        back_populates="company"
    )

    employees = relationship(
        "Employee",
        back_populates="company"
    )


class Customer(Base):

    __tablename__ = "customers"

    id = Column(Integer, primary_key=True, index=True)

    company_id = Column(
        Integer,
        ForeignKey("companies.id"),
        nullable=False,
        index=True
    )

    name = Column(String(255), nullable=False)

    email = Column(String(255), nullable=True)

    phone = Column(String(50), nullable=True)

    status = Column(String(30), default="active")

    created_at = Column(
        DateTime(timezone=True),
        default=utc_now
    )

    company = relationship(
        "Company",
        back_populates="customers"
    )


class Employee(Base):

    __tablename__ = "employees"

    id = Column(Integer, primary_key=True, index=True)

    company_id = Column(
        Integer,
        ForeignKey("companies.id"),
        nullable=False,
        index=True
    )

    employee_code = Column(String(100), nullable=False)

    name = Column(String(255), nullable=False)

    email = Column(String(255), nullable=False)

    role = Column(String(100), default="employee")

    active = Column(Boolean, default=True)

    created_at = Column(
        DateTime(timezone=True),
        default=utc_now
    )

    company = relationship(
        "Company",
        back_populates="employees"
    )

    __table_args__ = (
        Index(
            "ix_employee_company_code",
            "company_id",
            "employee_code",
            unique=True
        ),
    )


class AuditLog(Base):

    __tablename__ = "audit_logs"

    id = Column(Integer, primary_key=True, index=True)

    company_id = Column(
        Integer,
        ForeignKey("companies.id"),
        nullable=True,
        index=True
    )

    actor = Column(String(255), nullable=False)

    action = Column(String(255), nullable=False)

    resource = Column(String(255), nullable=True)

    details = Column(Text, nullable=True)

    severity = Column(String(30), default="INFO")

    created_at = Column(
        DateTime(timezone=True),
        default=utc_now,
        index=True
    )
  
