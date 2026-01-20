from pydantic import BaseModel
from typing import Optional

class OrderBase(BaseModel):
    product_id: int
    quantity: int

class OrderCreate(OrderBase):
    pass

class Order(OrderBase):
    id: int
    product_name: str
    total_price: float
    status: str = "pending"
    
    class Config:
        from_attributes = True
