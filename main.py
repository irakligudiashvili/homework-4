from fastapi import FastAPI
from routes import rooms_router, students_router
import json
import yaml


app = FastAPI(
    title="Student & Room Management API",
    description="""
        REST API for managing students & rooms. Supported features:
        
        - CRUD operations for students
        - CRUD operations for rooms
        - An endpoint to find all students in a specific room
        - A mechanism to move a student from one room to another
    """,
    version="1.0.0"
)


app.include_router(rooms_router, prefix='/api/v1')
app.include_router(students_router, prefix='/api/v1')

data = app.openapi()

with open("openapi.json", "w") as f:
    json.dump(data, f, indent=4)

with open("openapi.yaml", "w") as f:
    yaml.dump(data, f, sort_keys=False)
