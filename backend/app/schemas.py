from pydantic import BaseModel
from typing import List, Optional


class EmployeeResponse(BaseModel):
    id: int
    name: str
    position: int
    is_on_leave: bool

    class Config:
        from_attributes = True


class DepartmentResponse(BaseModel):
    id: int
    name: str
    cleaning_duty_key: str
    display_order: int
    employees: List[EmployeeResponse]

    class Config:
        from_attributes = True


class DutyEmployeeResponse(BaseModel):
    id: int
    name: str

    class Config:
        from_attributes = True


class DutyResponse(BaseModel):
    duty_type: str
    employee: Optional[DutyEmployeeResponse]

    class Config:
        from_attributes = True


class BoardResponse(BaseModel):
    departments: List[DepartmentResponse]
    on_leave: List[EmployeeResponse]
    duties: List[DutyResponse]
    note: Optional[str]

class ToggleLeaveResponse(BaseModel):
    id: int
    name: str
    is_on_leave: bool

    class Config:
        from_attributes = True

class SwapEmployeesRequest(BaseModel):
    employee_id_1: int
    employee_id_2: int

class ReplaceDutyRequest(BaseModel):
    duty_type: str
    employee_id: int

class NoteRequest(BaseModel):
    note_text: str

class ReviewCreateRequest(BaseModel):
    name: str

class ReviewUpdateRequest(BaseModel):
    amount: int