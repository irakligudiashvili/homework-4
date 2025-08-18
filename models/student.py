from pydantic import BaseModel


class Student(BaseModel):
    id: int
    name: str
    room_id: int
