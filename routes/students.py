from fastapi import APIRouter, HTTPException, status, Body, Query
from models import Student
from storage import students, rooms
from typing import List, Optional


router = APIRouter(prefix="/students")


@router.get(
    "/",
    response_model=List[Student],
    summary="Get all students",
    description="""
## Endpoint Description
Retrieves a list of all students currently stored

## Path Parameters
- None

## Query Parameters
- page: integer - Page number, starting from 1
- limit: integer - Number of students per page (max 100)
- search: string - Search students by name (case-insensitive)
- room_id: integer - Filter students by assigned room

## Request Body
- None

## Responses
- **200 OK**: Returns JSON array of all students
- **404 Not Found**: No students exist in the system
    """,
    tags=["Students"],
    responses={
        200: {
            "description": "Students retrieved",
            "content": {
                "application/json": {
                    "example": {
                        "page": 1,
                        "limit": 2,
                        "total": 5,
                        "students": [
                            {"id": 1, "name": "John", "room_id": 1},
                            {"id": 2, "name": "Jane", "room_id": 2}
                        ]
                    }
                }
            }
        },
        404: {
            "description": "No students found",
            "content": {
                "application/json": {
                    "example": {
                        "detail": "No students found"
                    }
                }
            }
        }
    }
)
def get_students(
    page: int = Query(
        1,
        ge=1,
        description="Page number, starting from 1"
    ),
    limit: int = Query(
        10,
        ge=1,
        le=100,
        description="Number of students per page"
    ),
    search: Optional[str] = Query(
        None,
        description="Search students by name"
    ),
    room_id: Optional[int] = Query(
        None,
        description="Search students by room ID"
    )
):
    filtered = students

    if search:
        filtered = [s for s in filtered if search.lower() in s["name"].lower()]

    if room_id is not None:
        filtered = [s for s in filtered if s.get("room_id" == room_id)]

    if not filtered:
        raise HTTPException(
            status_code=404,
            detail="No students found"
        )

    total = len(filtered)
    start = (page - 1) * limit
    end = start + limit
    paginated_students = filtered[start:end]

    return {
        "page": page,
        "limit": limit,
        "total": total,
        "students": paginated_students
    }


@router.get(
    "/{student_id}/",
    response_model=Student,
    summary="Get specific student",
    description="""
## Endpoint Description
Retrieves the details of a specific student by ID

## Path Parameters
- student_id: integer - ID of the student to retrieve

## Query Parameters
- None

## Request Body
- None

## Responses
- **200 OK**: Returns JSON with student's id, name and room_id
- **404 Not Found**: Student with given ID doesn't exist
    """,
    tags=["Students"],
    responses={
        200: {
            "description": "Student retrieved",
            "content": {
                "application/json": {
                    "example": {
                        "id": 1, "name": "John", "room_id": 1
                    }
                }
            }
        },
        404: {
            "description": "Specific student not found",
            "content": {
                "application/json": {
                    "example": {
                        "detail": "Student with id 1 not found"
                    }
                }
            }
        }
    }
)
def get_student(student_id: int):
    for s in students:
        if s.id == student_id:
            return s

    raise HTTPException(
        status_code=404,
        detail=f"Student with id {student_id} not found"
    )


@router.post(
    "/",
    response_model=Student,
    summary="Create a new student",
    description="""
## Endpoint Description
Create and add a new student with a unique ID and assign to an existing room

## Path Parameters
- None

## Query Parameters
- None

## Request Body
- Student - Json object containing:
    - id: integer
    - name: string
    - room_id: integer

## Responses
- **201 Created**: Student successfully created
- **400 Bad Request**: Student with same ID already exists
- **404 Not Found**: Room with given ID doesn't exist
    """,
    tags=["Students"],
    status_code=status.HTTP_201_CREATED,
    responses={
        201: {
            "description": "Student created successfully",
            "content": {
                "application/json": {
                    "example": {
                        "id": 1, "name": "John", "room_id": 1
                    }
                }
            }
        },
        400: {
            "description": "Student with id already exists",
            "content": {
                "application/json": {
                    "example": {
                        "detail": "Student with id 1 already exists"
                    }
                }
            }
        },
        404: {
            "description": "Room with id doesn't exist",
            "content": {
                "application/json": {
                    "example": {
                        "detail": "Room with id 1 doesn't exist"
                    }
                }
            }
        }
    }
)
def create_student(student: Student):
    if any(s.id == student.id for s in students):
        raise HTTPException(
            status_code=400,
            detail=f"student with id {student.id} already exists"
        )

    if student.room_id is not None and not any(
        r.id == student.room_id for r in rooms
    ):
        raise HTTPException(
            status_code=404,
            detail=f"Room with id {student.room_id} doesn't exist"
        )

    students.append(student)

    return student


@router.delete(
    "/{student_id}/",
    response_model=Student,
    summary="Delete a student",
    description="""
## Endpoint Description
Delete an existing student by ID and return its details

## Path Parameters
- student_id: integer - ID of the student to retrieve

## Query Parameters
- None

## Request Body
- None

## Responses
- **200 OK**: Returns deleted student's details
- **404 Not Found**: Student with given ID doesn't exist
    """,
    tags=["Students"],
    responses={
        200: {
            "description": "Student deleted",
            "content": {
                "application/json": {
                    "example": {
                        "id": 2, "name": "Jane", "room_id": 2
                    }
                }
            }
        },
        404: {
            "description": "Student with id doesn't exist",
            "content": {
                "application/json": {
                    "example": {
                        "detail": "Student with id 2 doesn't exist"
                    }
                }
            }
        }
    }
)
def delete_student(student_id: int):
    for s in students:
        if s.id == student_id:
            students.remove(s)
            return s

    raise HTTPException(
        status_code=404,
        detail=f"Student with id {student_id} not found"
    )


@router.patch(
    "/{student_id}/rename/",
    response_model=Student,
    summary="Rename student",
    description="""
## Endpoint Description
Update the name of an existing student by ID. 
New name must be different from the current one.

## Path Parameters
- student_id: integer - ID of the student to rename

## Query Parameters
- None

## Request Body
- new_name: string - New name for the student

## Responses
- **200 OK**: Returns student with updated name
- **400 Bad Request**: New name is identical to current name
- **404 Not Found**: Student with given ID doesn't exist
    """,
    tags=["Students"],
    responses={
        200: {
            "description": "Student renamed",
            "content": {
                "application/json": {
                    "example": {
                        "id": 1, "new_name": "John"
                    }
                }
            }
        },
        400: {
            "description": "Student already has that name",
            "application/json": {
                "example": {
                    "detail": "New name can't be the same as the current one"
                }
            }
        },
        404: {
            "description": "Student with id doesn't exist",
            "application/json": {
                "example": {
                    "detail": "Student with id 1 not found"
                }
            }
        }
    }
)
def rename_student(student_id: int, new_name: str = Body(...)):
    for s in students:
        if s.id == student_id:
            if s.name == new_name:
                raise HTTPException(
                    status_code=400,
                    detail="New name can't be the same as the current name"
                )

            s.name = new_name
            return s

    raise HTTPException(
        status_code=404,
        detail=f"Student with id {student_id} not found"
    )


@router.patch(
    "/{student_id}/move/",
    response_model=Student,
    summary="Move student to another room",
    description="""
## Endpoint Description
Move an existing student to another existing room by IDs

## Path Parameters
- student_id: integer - ID of the student to move

## Query Parameters
- None

## Request Body
- room_id: integer - ID of the room to move the student into

## Responses
- **200 OK**: Returns student after moving to new room
- **400 Bad Request**: Student is already in the specified room
- **404 Not Found**: Student or room with given ID doesn't exist
    """,
    tags=["Students", "Rooms"],
    responses={
        200: {
            "description": "Student moved to different room",
            "content": {
                "application/json": {
                    "example": {
                        "id": 1, "new_room_id": 2
                    }
                }
            }
        },
        400: {
            "description": "Student is already in the room",
            "content": {
                "application/json": {
                    "example": {
                        "detail": "Student 1 is already in room 2"
                    }
                }
            }
        },
        404: {
            "description": "Student or room not found",
            "content": {
                "application/json": {
                    "example": {
                        "detail": "Room with id 2 doesn't exist"
                    }
                }
            }
        }
    }
)
def move_student(student_id: int, new_room_id: int = Body(...)):
    if not any(r.id == new_room_id for r in rooms):
        raise HTTPException(
            status_code=404,
            detail=f"Room with id {new_room_id} not found"
        )

    for s in students:
        if s.id == student_id:
            if s.room_id == new_room_id:
                raise HTTPException(
                    status_code=400,
                    detail=f"Student {s.id} is already in room {new_room_id}"
                )

            s.room_id = new_room_id
            return s

    raise HTTPException(
        status_code=404,
        detail=f"Student with id {student_id} not found"
    )
