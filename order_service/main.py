from fastapi import FastAPI, HTTPException
from models import Order, OrderCreate
from typing import List
import threading
import grpc_server
import grpc_client

app = FastAPI(title="Order Service", version="1.0.0")

# In-memory database
orders_db: dict[int, Order] = {}
order_id_counter = 1

@app.on_event("startup")
async def startup_event():
    """Start gRPC server in background thread"""
    grpc_thread = threading.Thread(target=grpc_server.serve, daemon=True)
    grpc_thread.start()
    print("gRPC server started on port 50052")

@app.get("/")
def root():
    return {"service": "Order Service", "status": "running"}

@app.get("/health")
def health_check():
    return {"status": "healthy"}

@app.get("/orders", response_model=List[Order])
def list_orders():
    """Get all orders"""
    return list(orders_db.values())

@app.get("/orders/{order_id}", response_model=Order)
def get_order(order_id: int):
    """Get order by ID"""
    if order_id not in orders_db:
        raise HTTPException(status_code=404, detail="Order not found")
    return orders_db[order_id]

def create_order_internal(product_id: int, quantity: int) -> Order:
    """Create order (internal function for gRPC)"""
    global order_id_counter
    
    # Get product info via gRPC from Product Service
    product = grpc_client.get_product(product_id)
    if not product:
        return None
    
    new_order = Order(
        id=order_id_counter,
        product_id=product_id,
        product_name=product["name"],
        quantity=quantity,
        total_price=product["price"] * quantity,
        status="confirmed"
    )
    orders_db[order_id_counter] = new_order
    order_id_counter += 1
    return new_order

@app.post("/orders", response_model=Order, status_code=201)
def create_order(order: OrderCreate):
    """Create a new order - calls Product Service via gRPC"""
    global order_id_counter
    
    # Get product info via gRPC from Product Service
    print(f"Calling Product Service gRPC to get product {order.product_id}")
    product = grpc_client.get_product(order.product_id)
    
    if not product:
        raise HTTPException(status_code=404, detail="Product not found")
    
    new_order = Order(
        id=order_id_counter,
        product_id=order.product_id,
        product_name=product["name"],
        quantity=order.quantity,
        total_price=product["price"] * order.quantity,
        status="confirmed"
    )
    orders_db[order_id_counter] = new_order
    order_id_counter += 1
    
    print(f"Order created: {new_order.id} for product {product['name']}")
    return new_order

# Export for gRPC access
def get_orders_db():
    return orders_db
