from __future__ import annotations

from datetime import date
from typing import Optional

from sqlalchemy import Column, Date, ForeignKey, Integer, String, Text
from sqlalchemy.dialects.sqlite import JSON
from sqlalchemy.orm import DeclarativeBase, relationship


class Base(DeclarativeBase):
    pass


class Municipality(Base):
    __tablename__ = "municipalities"

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String, unique=True, nullable=False)
    website_url = Column(String, nullable=True)
    careers_url = Column(String, nullable=True)
    system_type = Column(String, nullable=True)
    notes = Column(Text, nullable=True)

    job_postings = relationship("JobPosting", back_populates="municipality", cascade="all, delete-orphan")
    form_mappings = relationship("FormMapping", back_populates="municipality", cascade="all, delete-orphan")


class JobPosting(Base):
    __tablename__ = "job_postings"

    id = Column(Integer, primary_key=True, index=True)
    municipality_id = Column(Integer, ForeignKey("municipalities.id"))
    title = Column(String, nullable=False)
    department = Column(String, nullable=True)
    employment_type = Column(String, nullable=True)
    location_text = Column(String, nullable=True)
    description_text = Column(Text, nullable=True)
    description_html = Column(Text, nullable=True)
    apply_url = Column(String, nullable=True)
    posted_date = Column(Date, nullable=True)
    closing_date = Column(Date, nullable=True)
    raw_source_data_json = Column(JSON, nullable=True)

    municipality = relationship("Municipality", back_populates="job_postings")


class UserProfile(Base):
    __tablename__ = "user_profiles"

    id = Column(Integer, primary_key=True, index=True)
    email = Column(String, nullable=False, unique=True)
    name_first = Column(String, nullable=False)
    name_last = Column(String, nullable=False)
    phone = Column(String, nullable=True)
    address_line1 = Column(String, nullable=True)
    address_line2 = Column(String, nullable=True)
    city = Column(String, nullable=True)
    state = Column(String, nullable=True)
    zip = Column(String, nullable=True)
    work_history_json = Column(JSON, nullable=True)
    education_history_json = Column(JSON, nullable=True)
    licenses_certifications_json = Column(JSON, nullable=True)
    extra_fields_json = Column(JSON, nullable=True)


class FormMapping(Base):
    __tablename__ = "form_mappings"

    id = Column(Integer, primary_key=True, index=True)
    municipality_id = Column(Integer, ForeignKey("municipalities.id"))
    system_type = Column(String, nullable=True)
    form_identifier = Column(String, nullable=True)
    field_mappings_json = Column(JSON, nullable=True)

    municipality = relationship("Municipality", back_populates="form_mappings")
