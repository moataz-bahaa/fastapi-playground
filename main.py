import utils.session
from typing import List, Optional

from fastapi import FastAPI, HTTPException, Path, Query, status
from pydantic import BaseModel, Field


class TodoBase(BaseModel):
    name: str = Field(..., min_length=1, max_length=100)
    description: Optional[str] = Field(None, max_length=500)


class TodoCreate(TodoBase):
    pass


class TodoUpdate(BaseModel):
    name: Optional[str] = Field(None, min_length=1, max_length=100)
    description: Optional[str] = Field(None, max_length=500)


class Todo(TodoBase):
    id: int


app = FastAPI(title="Todo API", version="1.0")


# In-memory store (for demo / prototyping). Replace with a real database in production.
_todos: List[Todo] = [
    Todo(id=1, name="sports", description="Go to the gym"),
    Todo(id=2, name="Read", description="Go to the gym"),
    Todo(id=3, name="shop", description="Go to the gym"),
    Todo(id=4, name="Study", description="Go to the gym"),
    Todo(id=5, name="Meditate", description="Go to the gym"),
]


def _get_next_id() -> int:
    if not _todos:
        return 1
    return max(todo.id for todo in _todos) + 1


def _find_todo_index(todo_id: int) -> Optional[int]:
    for index, todo in enumerate(_todos):
        if todo.id == todo_id:
            return index
    return None


@app.get("/", response_model=dict)
def health_check():
    return {"status": "success", "message": "server is working"}


@app.get("/todos", response_model=List[Todo])
def list_todos(
    limit: int = Query(10, ge=1, le=100),
    offset: int = Query(0, ge=0),
    search: Optional[str] = Query(None, min_length=1),
):
    todos = _todos
    if search:
        todos = [t for t in todos if search.lower() in t.name.lower()]
    return todos[offset : offset + limit]


@app.get("/todos/{todo_id}", response_model=Todo)
def get_todo(todo_id: int = Path(..., ge=1)):
    index = _find_todo_index(todo_id)
    if index is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND, detail="Todo not found"
        )
    return _todos[index]


@app.post(
    "/todos",
    response_model=Todo,
    status_code=status.HTTP_201_CREATED,
)
def create_todo(todo_in: TodoCreate):
    todo = Todo(id=_get_next_id(), **todo_in.dict())
    _todos.append(todo)
    return todo


@app.put("/todos/{todo_id}", response_model=Todo)
def replace_todo(todo_id: int, todo_in: TodoCreate):
    index = _find_todo_index(todo_id)
    if index is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND, detail="Todo not found"
        )

    updated = Todo(id=todo_id, **todo_in.dict())
    _todos[index] = updated
    return updated


@app.patch("/todos/{todo_id}", response_model=Todo)
def update_todo(todo_id: int, todo_in: TodoUpdate):
    index = _find_todo_index(todo_id)
    if index is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND, detail="Todo not found"
        )

    stored = _todos[index]
    updated_data = todo_in.dict(exclude_unset=True)
    updated = stored.copy(update=updated_data)
    _todos[index] = updated
    return updated


@app.delete("/todos/{todo_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_todo(todo_id: int):
    """Delete a todo by its ID."""
    index = _find_todo_index(todo_id)
    if index is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND, detail="Todo not found"
        )

    _todos.pop(index)
    return None
