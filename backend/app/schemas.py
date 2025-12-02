from __future__ import annotations

from datetime import date
from typing import Any, Dict, List, Optional

from pydantic import BaseModel, Field, EmailStr


class MunicipalityBase(BaseModel):
    name: str
    website_url: Optional[str] = None
    careers_url: Optional[str] = None
    system_type: Optional[str] = None
    notes: Optional[str] = None


class MunicipalityCreate(MunicipalityBase):
    pass


class MunicipalityRead(MunicipalityBase):
    id: int

    class Config:
        from_attributes = True


class JobPostingBase(BaseModel):
    municipality_id: int
    title: str
    department: Optional[str] = None
    employment_type: Optional[str] = None
    location_text: Optional[str] = None
    description_text: Optional[str] = None
    description_html: Optional[str] = None
    apply_url: Optional[str] = None
    posted_date: Optional[date] = None
    closing_date: Optional[date] = None
    raw_source_data_json: Optional[Dict[str, Any]] = None


class JobPostingCreate(JobPostingBase):
    pass


class JobPostingRead(JobPostingBase):
    id: int
    municipality: Optional[MunicipalityRead] = None

    class Config:
        from_attributes = True


class UserProfileBase(BaseModel):
    email: EmailStr
    name_first: str
    name_last: str
    phone: Optional[str] = None
    address_line1: Optional[str] = None
    address_line2: Optional[str] = None
    city: Optional[str] = None
    state: Optional[str] = None
    zip: Optional[str] = None
    work_history_json: Optional[List[Dict[str, Any]]] = Field(default=None, description="List of work history entries")
    education_history_json: Optional[List[Dict[str, Any]]] = None
    licenses_certifications_json: Optional[List[Dict[str, Any]]] = None
    extra_fields_json: Optional[Dict[str, Any]] = None


class UserProfileCreate(UserProfileBase):
    pass


class UserProfileRead(UserProfileBase):
    id: int

    class Config:
        from_attributes = True


class FormMappingBase(BaseModel):
    municipality_id: int
    system_type: Optional[str] = None
    form_identifier: Optional[str] = None
    field_mappings_json: Optional[Dict[str, Any]] = None


class FormMappingCreate(FormMappingBase):
    pass


class FormMappingRead(FormMappingBase):
    id: int

    class Config:
        from_attributes = True


class AutofillRequest(BaseModel):
    profile_id: int
    job_id: int


class AutofillPreview(BaseModel):
    job_id: int
    municipality: Optional[str]
    system_type: Optional[str]
    profile_fields: Dict[str, Any]
    form_fill: Dict[str, Any]
