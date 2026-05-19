from fastapi import FastAPI, Depends, HTTPException
from sqlalchemy.orm import Session, selectinload
 
from fastapi.middleware.cors import CORSMiddleware

from app.database import get_db
from app.models import Department, Employee
from app.schemas import SwapEmployeesRequest
from datetime import date
from app.models import Duty
from app.schemas import ReplaceDutyRequest
from app.models import DutyNote
from app.schemas import NoteRequest
from app.models import ReviewScore
from app.schemas import ReviewCreateRequest, ReviewUpdateRequest

from app.models import Department, Employee, Duty, DutyNote, ReviewScore

app = FastAPI(title="Warehouse Duty Board API")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5173", "http://127.0.0.1:5173"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.get("/")
def root():
    return {"status": "running"}


@app.get("/board")
def get_board(db: Session = Depends(get_db)):

    departments = (
        db.query(Department)
        .options(selectinload(Department.employees))
        .order_by(Department.display_order)
        .all()
    )

    board = []

    for department in departments:
        active_employees = [
            emp for emp in department.employees
            if emp.is_active and not emp.is_on_leave
        ]

        active_employees.sort(key=lambda emp: emp.position)

        board.append({
            "id": department.id,
            "name": department.name,
            "cleaning_duty_key": department.cleaning_duty_key,
            "display_order": department.display_order,
            "employees": [
                {
                    "id": emp.id,
                    "name": emp.name,
                    "position": emp.position,
                    "is_on_leave": emp.is_on_leave,
                }
                for emp in active_employees
            ]
        })

    on_leave = (
        db.query(Employee)
        .filter(Employee.is_on_leave == True)
        .order_by(Employee.name)
        .all()
    )

    today = date.today()

    duties = (
        db.query(Duty)
        .filter(Duty.duty_date == today)
        .all()
    )

    note = (
        db.query(DutyNote)
        .filter(DutyNote.note_date == today)
        .first()
    )

    return {
        "departments": board,
        "on_leave": [
            {
                "id": emp.id,
                "name": emp.name,
                "position": emp.position,
                "is_on_leave": emp.is_on_leave,
            }
            for emp in on_leave
        ],
        "duties": [
            {
                "id": duty.id,
                "duty_type": duty.duty_type,
                "employee": {
                    "id": duty.employee.id,
                    "name": duty.employee.name
                } if duty.employee else None,
                "manually_overridden": duty.manually_overridden
            }
            for duty in duties
        ],
        "note": note.note_text if note else ""
    }

@app.post("/employees/{employee_id}/toggle-leave")
def toggle_leave(employee_id: int, db: Session = Depends(get_db)):

    employee = (
        db.query(Employee)
        .filter(Employee.id == employee_id)
        .first()
    )

    if not employee:
        raise HTTPException(status_code=404, detail="Employee not found")

    # Turning leave ON
    if employee.is_on_leave == False:
        employee.is_on_leave = True
        db.commit()
        db.refresh(employee)

        return {
            "id": employee.id,
            "name": employee.name,
            "is_on_leave": employee.is_on_leave,
            "message": "Employee moved to On Leave"
        }

    # Turning leave OFF
    employee.is_on_leave = False
    employee.position = 1

    employees_in_department = (
        db.query(Employee)
        .filter(
            Employee.department_id == employee.department_id,
            Employee.id != employee.id,
            Employee.is_on_leave == False,
            Employee.is_active == True
        )
        .order_by(Employee.position)
        .all()
    )

    position = 2

    for emp in employees_in_department:
        emp.position = position
        position += 1

    db.commit()
    db.refresh(employee)

    return {
        "id": employee.id,
        "name": employee.name,
        "is_on_leave": employee.is_on_leave,
        "message": "Employee returned to top of department"
    }

@app.post("/employees/swap")
def swap_employees(
    request: SwapEmployeesRequest,
    db: Session = Depends(get_db)
):
    emp1 = db.query(Employee).filter(Employee.id == request.employee_id_1).first()
    emp2 = db.query(Employee).filter(Employee.id == request.employee_id_2).first()

    if not emp1 or not emp2:
        raise HTTPException(status_code=404, detail="Employee not found")

    if emp1.department_id != emp2.department_id:
        raise HTTPException(status_code=400, detail="Can only swap within the same department")

    if emp1.is_on_leave or emp2.is_on_leave:
        raise HTTPException(status_code=400, detail="Cannot swap employees on leave")

    emp1.position, emp2.position = emp2.position, emp1.position

    db.commit()

    return {"message": "Employees swapped successfully"}

@app.get("/duties/today")
def get_today_duties(db: Session = Depends(get_db)):
    today = date.today()

    duties = (
        db.query(Duty)
        .filter(Duty.duty_date == today)
        .all()
    )

    return [
        {
            "id": duty.id,
            "duty_date": duty.duty_date,
            "duty_type": duty.duty_type,
            "employee": {
                "id": duty.employee.id,
                "name": duty.employee.name,
            } if duty.employee else None,
            "manually_overridden": duty.manually_overridden,
        }
        for duty in duties
    ]

@app.post("/duties/replace")
def replace_duty(
    request: ReplaceDutyRequest,
    db: Session = Depends(get_db)
):
    today = date.today()

    employee = (
        db.query(Employee)
        .filter(Employee.id == request.employee_id)
        .first()
    )

    if not employee:
        raise HTTPException(status_code=404, detail="Employee not found")

    if employee.is_on_leave:
        raise HTTPException(status_code=400, detail="Employee is on leave")

    allowed_duties = [
        "host",
        "adminmarketing_cleaner",
        "warehouse_cleaner",
        "sales_cleaner"
    ]

    if request.duty_type not in allowed_duties:
        raise HTTPException(status_code=400, detail="Invalid duty type")

    # Cleaner must stay within department
    if request.duty_type != "host":
        department = (
            db.query(Department)
            .filter(Department.id == employee.department_id)
            .first()
        )

        if department.cleaning_duty_key != request.duty_type:
            raise HTTPException(
                status_code=400,
                detail="Cleaner replacement must be from the same department"
            )

    duty = (
        db.query(Duty)
        .filter(
            Duty.duty_date == today,
            Duty.duty_type == request.duty_type
        )
        .first()
    )

    if not duty:
        duty = Duty(
            duty_date=today,
            duty_type=request.duty_type,
            employee_id=employee.id,
            manually_overridden=True
        )
        db.add(duty)
    else:
        duty.employee_id = employee.id
        duty.manually_overridden = True

    db.commit()

    return {
        "message": "Duty replaced successfully",
        "duty_type": request.duty_type,
        "employee_id": employee.id,
        "employee_name": employee.name
    }

@app.post("/notes/today")
def save_today_note(
    request: NoteRequest,
    db: Session = Depends(get_db)
):
    today = date.today()

    note = (
        db.query(DutyNote)
        .filter(DutyNote.note_date == today)
        .first()
    )

    if not note:
        note = DutyNote(
            note_date=today,
            note_text=request.note_text
        )
        db.add(note)
    else:
        note.note_text = request.note_text

    db.commit()

    return {
        "message": "Note saved successfully",
        "note_date": today,
        "note_text": request.note_text
    }

@app.get("/notes/today")
def get_today_note(db: Session = Depends(get_db)):
    today = date.today()

    note = (
        db.query(DutyNote)
        .filter(DutyNote.note_date == today)
        .first()
    )

    return {
        "note_date": today,
        "note_text": note.note_text if note else ""
    }

@app.get("/reviews")
def get_reviews(db: Session = Depends(get_db)):
    reviews = (
        db.query(ReviewScore)
        .order_by(ReviewScore.review_count.desc(), ReviewScore.name)
        .all()
    )

    return [
        {
            "id": review.id,
            "name": review.name,
            "review_count": review.review_count
        }
        for review in reviews
    ]

@app.post("/reviews")
def add_review_person(
    request: ReviewCreateRequest,
    db: Session = Depends(get_db)
):
    existing = (
        db.query(ReviewScore)
        .filter(ReviewScore.name == request.name)
        .first()
    )

    if existing:
        raise HTTPException(status_code=400, detail="Name already exists")

    review = ReviewScore(
        name=request.name,
        review_count=0
    )

    db.add(review)
    db.commit()
    db.refresh(review)

    return {
        "id": review.id,
        "name": review.name,
        "review_count": review.review_count
    }

@app.post("/reviews/{review_id}/change")
def change_review_count(
    review_id: int,
    request: ReviewUpdateRequest,
    db: Session = Depends(get_db)
):
    review = (
        db.query(ReviewScore)
        .filter(ReviewScore.id == review_id)
        .first()
    )

    if not review:
        raise HTTPException(status_code=404, detail="Review person not found")

    review.review_count = max(0, review.review_count + request.amount)

    db.commit()
    db.refresh(review)

    return {
        "id": review.id,
        "name": review.name,
        "review_count": review.review_count
    }