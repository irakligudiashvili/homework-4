from fastapi import APIRouter, HTTPException, status, Body, Query
from models import Room, Student
from storage import students, rooms
from typing import List, Optional


router = APIRouter(prefix="/rooms")


@router.get(
    "/",
    response_model=List[Room],
    summary="Get all rooms",
    description="""
## Endpoint Description
Retrieves a list of all rooms currently stored

## Path Parameters
- None

## Query Parameters
- None

## Request Body
- None

## Response
- **200 OK**: Returns a JSON array of all rooms
- **404 Not Found**: No rooms exist in the system
    """,
    tags=["Rooms"],
    responses={
        200: {
            "description": "Rooms retrieved",
            "content": {
                "application/json": {
                    "example": {
                        "page": 1,
                        "limit": 2,
                        "total": 1,
                        "rooms": [
                            {"id": 2, "name": "History Class"}
                        ]
                    }
                }
            }
        },
        404: {
            "description": "No rooms found",
            "content": {
                "application/json": {
                    "example": {
                        "detail": "No rooms found"
                    }
                }
            }
        }
    }
)
def get_rooms(
    page: int = Query(
        1,
        ge=1,
        description="Page number"
    ),
    limit: int = Query(
        10,
        ge=1,
        le=100,
        description="Number of rooms per page"
    ),
    search: Optional[str] = Query(
        None,
        description="Search rooms by name"
    ),
    min_id: Optional[int] = Query(
        None,
        description="Filter rooms with id >= min_id"
    ),
    max_id: Optional[int] = Query(
        None,
        description="Filter rooms with id <= max_id"
    )
):
    filtered = rooms

    if search:
        filtered = [r for r in filtered if search.lower() in r.name.lower()]

    if min_id is not None:
        filtered = [r for r in filtered if r.id >= min_id]
    if max_id is not None:
        filtered = [r for r in filtered if r.id <= max_id]

    if not filtered:
        raise HTTPException(
            status_code=404,
            detail="No rooms found"
        )

    total = len(filtered)
    start = (page - 1) * limit
    end = start + limit
    paginated_rooms = filtered[start:end]

    return {
        "page": page,
        "limit": limit,
        "total": total,
        "rooms": paginated_rooms
    }


@router.get(
    "/{room_id}/",
    response_model=Room,
    summary="Get specific room",
    description="""
## Endpoint Description
Retrieves the details of a specific room by ID

## Path Parameters
- room_id: integer - ID of the room to retrieve

## Query Parameters
- None

## Request Body
- None

## Responses
- **200 OK**: Returns JSON with room's id and name
- **404 Not Found**: Student with given ID doesn't exist
    """,
    tags=["Rooms"],
    responses={
        200: {
            "description": "Room retrieved",
            "content": {
                "application/json": {
                    "example": {
                        "id": 1, "name": "Math Class"
                    }
                }
            }
        },
        404: {
            "description": "Room not found",
            "content": {
                "application/json": {
                    "example": {
                        "detail": "Room with id 1 not found"
                    }
                }
            }
        }
    }
)
def get_room(room_id: int):
    for r in rooms:
        if r.id == room_id:
            return r
    raise HTTPException(
        status_code=404,
        detail=f"Room with id {room_id} not found"
    )


@router.post(
    "/",
    response_model=Room,
    summary="Create a new room",
    description="""
## Endpoint Description
Create and add a new  room with a unique ID

## Path Parameters
- None

## Query Parameters
- None

## Request Body
- Room - Json object containing:
    - id: integer
    - name: string

## Responses
- **201 Created**: Room successfully created
- **400 Bad Request**: Room with given ID already exists
    """,
    tags=["Rooms"],
    status_code=status.HTTP_201_CREATED,
    responses={
        201: {
            "description": "Room created successfully",
            "content": {
                "application/json": {
                    "example": {
                        "id": 3, "name": "English Class"
                    }
                }
            }
        },
        400: {
            "description": "Room with id already exists",
            "content": {
                "application/json": {
                    "example": {
                        "detail": "Room with id 3 already exists"
                    }
                }
            }
        },
    }
)
def create_room(room: Room):
    if any(r.id == room.id for r in rooms):
        raise HTTPException(
            status_code=400,
            detail=f"Room with id {room.id} already exists"
        )

    rooms.append(room)
    return room


@router.delete(
    "/{room_id}/",
    response_model=Room,
    summary="Delete a room",
    description="""
## Endpoint Description
Delete an existing room by its ID and return its details

## Path Parameters
- room_id: integer - ID of the room to delete

## Query Parameters
- None

## Request Body
- None

## Responses
- **200 OK**: Returns deleted room's details
- **404 Not Found**: Student with given ID doesn't exist
    """,
    tags=["Rooms"],
    responses={
        200: {
            "description": "Room deleted",
            "content": {
                "application/json": {
                    "example": {
                        "id": 2, "name": "History Class"
                    }
                }
            }
        },
        404: {
            "description": "Room with id doesn't exist",
            "content": {
                "application/json": {
                    "example": {
                        "detail": "Room with id 2 not found"
                    }
                }
            }
        }
    }
)
def delete_room(room_id: int):
    for r in rooms:
        if r.id == room_id:
            rooms.remove(r)
            return r

    raise HTTPException(
        status_code=404,
        detail=f"Room with id {room_id} not found"
    )


@router.patch(
    "/{room_id}/rename/",
    response_model=Room,
    summary="Rename a room",
    description="""
## Endpoint Description
Update the name of an existing room by ID.
New name must be different from the current one.

## Path Parameters
- room_id: integer - ID of the room to rename

## Query Parameters
- None

## Request Body
- new_name: string - New name for the room

## Responses
- **200 OK**: Returns room with updated name
- **400 Bad Request**: Room name is identical to current name
- **404 Not Found**: Room with given ID doesn't exist
    """,
    tags=["Rooms"],
    responses={
        200: {
            "description": "Renamed room",
            "content": {
                "application/json": {
                    "example": {
                        "id": 1, "name": "Biology Class"
                    }
                }
            }
        },
        400: {
            "description": "Room already has that name",
            "content": {
                "application/json": {
                    "example": {
                        "detail": "New name cannot be the same as current"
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
def rename_room(room_id: int, new_name: str = Body(...)):
    for r in rooms:
        if r.id == room_id:
            if r.name == new_name:
                raise HTTPException(
                    status_code=400,
                    detail="New name cannot be the same as the current name"
                )

            r.name = new_name
            return r

    raise HTTPException(
        status_code=404,
        detail=f"Room with id {room_id} not found"
    )


@router.get(
    "/{room_id}/students/",
    response_model=List[Student],
    summary="Get students in specific room",
    description="""
## Endpoint Description
Retrieve all students assigned ot the room by its ID

## Path Parameters
- room_id: integer - ID of the room to fetch students from

## Query Parameters
- None

## Request Body
- None

## Responses
- **200 OK**: Returns a JSON array array of all students in the room
- **404 Not Found**: Room with given ID doesn't exist or has no students
    """,
    tags=["Students", "Rooms"],
    responses={
        200: {
            "description": "Students retrieved",
            "content": {
                "application/json": {
                    "example": [
                        {"id": 1, "name": "Alice", "room_id": 1},
                        {"id": 2, "name": "Bob", "room_id": 1}
                    ]
                }
            }
        },
        404: {
            "description": "Students or room not found",
            "content": {
                "application/json": {
                    "example": {
                        "detail": "No students found in room 1"
                    }
                }
            }
        }
    }
)
def get_students_from_room(room_id: int):
    if not any(r.id == room_id for r in rooms):
        raise HTTPException(
            status_code=404,
            detail=f"Room with id {room_id} not found"
        )

    s_in_room = []
    for s in students:
        if s.room_id == room_id:
            s_in_room.append(s)

    if not s_in_room:
        raise HTTPException(
            status_code=404,
            detail=f"No students found in room {room_id}"
        )

    return s_in_room
