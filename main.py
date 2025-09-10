from typing import Dict, List, Optional

from fastapi import FastAPI, HTTPException
from pydantic import BaseModel


app = FastAPI(title="Simple FastAPI Example", version="1.0.0")


class ItemCreate(BaseModel):
    name: str
    description: Optional[str] = None


class Item(ItemCreate):
    id: int


# In-memory storage for demo purposes only
items: Dict[int, Item] = {}
next_id: int = 1


@app.get("/", summary="Root endpoint")
def read_root() -> Dict[str, str]:
    return {"message": "API is running"}


@app.get("/health", summary="Health check")
def health() -> Dict[str, str]:
    return {"status": "ok"}


class EchoPayload(BaseModel):
    data: dict


@app.post("/echo", summary="Echo back the received JSON")
def echo(payload: EchoPayload) -> Dict[str, dict]:
    return {"received": payload.data}


@app.get("/items", response_model=List[Item], summary="List all items")
def list_items() -> List[Item]:
    return list(items.values())


@app.post("/items", response_model=Item, status_code=201, summary="Create a new item")
def create_item(payload: ItemCreate) -> Item:
    global next_id
    item = Item(id=next_id, **payload.dict())
    items[next_id] = item
    next_id += 1
    return item


@app.get("/items/{item_id}", response_model=Item, summary="Get one item by id")
def get_item(item_id: int) -> Item:
    if item_id not in items:
        raise HTTPException(status_code=404, detail="Item not found")
    return items[item_id]


@app.put("/items/{item_id}", response_model=Item, summary="Update an item")
def update_item(item_id: int, payload: ItemCreate) -> Item:
    if item_id not in items:
        raise HTTPException(status_code=404, detail="Item not found")
    updated = Item(id=item_id, **payload.dict())
    items[item_id] = updated
    return updated


@app.delete("/items/{item_id}", status_code=204, summary="Delete an item")
def delete_item(item_id: int) -> None:
    if item_id not in items:
        raise HTTPException(status_code=404, detail="Item not found")
    del items[item_id]
    return None


