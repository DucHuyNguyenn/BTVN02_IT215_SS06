from fastapi import FastAPI, HTTPException, status
from pydantic import BaseModel, Field, EmailStr

app = FastAPI()

students = [
    {"id": 1, "code": "SV001", "name": "Nguyen Van A", "email": "a@gmail.com", "age": 20},
    {"id": 2, "code": "SV002", "name": "Tran Thi B", "email": "b@gmail.com", "age": 22},
    {"id": 3, "code": "SV003", "name": "Le Van C", "email": "c@gmail.com", "age": 18}
]


class Student(BaseModel):
    code: str = Field(min_length=1)
    name: str = Field(min_length=1)
    email: EmailStr
    age: int = Field(gt=0)


@app.post("/students", status_code=status.HTTP_201_CREATED)
def create_student(student: Student):
    # Kiểm tra code trùng
    for s in students:
        if s["code"] == student.code:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Student code already exists"
            )

    new_student = {
        "id": max(s["id"] for s in students) + 1 if students else 1,
        "code": student.code,
        "name": student.name,
        "email": student.email,
        "age": student.age
    }

    students.append(new_student)

    return {
        "message": "Student created successfully",
        "student": new_student
    }


@app.get("/students")
def get_students(
    keyword: str | None = None,
    min_age: int | None = None,
    max_age: int | None = None
):
    result = students

    if keyword:
        keyword = keyword.lower()
        result = list(filter(
            lambda s:
                keyword in s["name"].lower()
                or keyword in s["code"].lower()
                or keyword in s["email"].lower(),
            result
        ))

    if min_age is not None:
        result = list(filter(
            lambda s: s["age"] >= min_age,
            result
        ))

    if max_age is not None:
        result = list(filter(
            lambda s: s["age"] <= max_age,
            result
        ))

    return {
        "total": len(result),
        "students": result
    }


@app.get("/students/{student_id}")
def get_student(student_id: int):
    for student in students:
        if student["id"] == student_id:
            return student

    raise HTTPException(
        status_code=status.HTTP_404_NOT_FOUND,
        detail="Student not found"
    )


@app.put("/students/{student_id}")
def update_student(student_id: int, student: Student):
    for s in students:
        if s["code"] == student.code and s["id"] != student_id:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Student code already exists"
            )

    for index, s in enumerate(students):
        if s["id"] == student_id:
            updated_student = {
                "id": student_id,
                "code": student.code,
                "name": student.name,
                "email": student.email,
                "age": student.age
            }

            students[index] = updated_student

            return {
                "message": "Student updated successfully",
                "student": updated_student
            }

    raise HTTPException(
        status_code=status.HTTP_404_NOT_FOUND,
        detail="Student not found"
    )


@app.delete("/students/{student_id}")
def delete_student(student_id: int):
    for index, student in enumerate(students):
        if student["id"] == student_id:
            deleted_student = students.pop(index)

            return {
                "message": "Student deleted successfully",
                "student": deleted_student
            }

    raise HTTPException(
        status_code=status.HTTP_404_NOT_FOUND,
        detail="Student not found"
    )