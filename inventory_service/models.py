from pydantic import BaseModel
from typing import Optional

class StockBase(BaseModel):
    product_id: int
    quantity: int

class StockUpdate(BaseModel):
    quantity: int

class Stock(StockBase):
    product_name: str
    
    class Config:
        from_attributes = True
