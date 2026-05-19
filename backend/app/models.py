from sqlalchemy import (
    Column,
    Integer,
    String,
    Boolean,
    ForeignKey,
    Date,
    Text,
    Enum,
    TIMESTAMP
)

from sqlalchemy.orm import relationship

from app.database import Base

class Department(Base):
    __tablename__ = "departments"

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String(100), nullable=False)
    cleaning_duty_key = Column(String(50), nullable=False)
    display_order = Column(Integer, default=0)

    employees = relationship("Employee", back_populates="department")

class Employee(Base):
    __tablename__ = "employees"

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String(100), nullable=False)
    email = Column(String(255))
    department_id = Column(Integer, ForeignKey("departments.id"))
    position = Column(Integer, nullable=False)
    is_on_leave = Column(Boolean, default=False)
    is_active = Column(Boolean, default=True)

    department = relationship("Department", back_populates="employees")

class Duty(Base):
    __tablename__ = "duties"

    id = Column(Integer, primary_key=True, index=True)

    duty_date = Column(Date, nullable=False)

    duty_type = Column(
        Enum(
            "host",
            "adminmarketing_cleaner",
            "warehouse_cleaner",
            "sales_cleaner",
            name="duty_type_enum"
        ),
        nullable=False
    )

    employee_id = Column(Integer, ForeignKey("employees.id"))

    manually_overridden = Column(Boolean, default=False)

    employee = relationship("Employee")

class DutyNote(Base):
    __tablename__ = "duty_notes"

    id = Column(Integer, primary_key=True, index=True)

    note_date = Column(Date, nullable=False)

    note_text = Column(Text)

class ReviewScore(Base):
    __tablename__ = "review_scores"

    id = Column(Integer, primary_key=True, index=True)

    name = Column(String(100), nullable=False)

    review_count = Column(Integer, default=0)

