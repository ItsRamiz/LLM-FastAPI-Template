import os
from fastapi import FastAPI
from pydantic import BaseModel
app = FastAPI()

class Item(BaseModel):
    text: str
    is_done: bool = False

items = []
@app.get("/")
def root():
    return {"Hello": "World"}

@app.post("/items")
def add_item(item: Item):
    items.append(item)
    return items

@app.get("/items/{item_id}")
def read_item(item_id: int):
    return items[item_id]

