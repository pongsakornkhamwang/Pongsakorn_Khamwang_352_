from fastapi import FastAPI, HTTPException
from models import Stock, StockUpdate
from typing import List
import threading
import grpc_server
import grpc_client

app = FastAPI(title="Inventory Service", version="1.0.0")

# In-memory database
stock_db: dict[int, Stock] = {}

@app.on_event("startup")
async def startup_event():
    """Start gRPC server in background thread"""
    grpc_thread = threading.Thread(target=grpc_server.serve, daemon=True)
    grpc_thread.start()
    print("gRPC server started on port 50053")

@app.get("/")
def root():
    return {"service": "Inventory Service", "status": "running"}

@app.get("/health")
def health_check():
    return {"status": "healthy"}

@app.get("/inventory", response_model=List[Stock])
def list_inventory():
    """Get all inventory - syncs with Product Service via gRPC"""
    # Get products from Product Service
    products = grpc_client.list_products()
    
    # Update stock database with any new products
    for product in products:
        if product["id"] not in stock_db:
            stock_db[product["id"]] = Stock(
                product_id=product["id"],
                product_name=product["name"],
                quantity=0
            )
        else:
            # Update product name if changed
            stock_db[product["id"]].product_name = product["name"]
    
    return list(stock_db.values())

@app.get("/inventory/{product_id}", response_model=Stock)
def get_inventory(product_id: int):
    """Get stock for a specific product"""
    if product_id not in stock_db:
        # Try to get from Product Service
        product = grpc_client.get_product(product_id)
        if not product:
            raise HTTPException(status_code=404, detail="Product not found")
        
        # Create new stock entry
        stock_db[product_id] = Stock(
            product_id=product_id,
            product_name=product["name"],
            quantity=0
        )
    
    return stock_db[product_id]

def update_stock_internal(product_id: int, quantity: int) -> Stock:
    """Update stock (internal function for gRPC)"""
    if product_id not in stock_db:
        product = grpc_client.get_product(product_id)
        if not product:
            return None
        stock_db[product_id] = Stock(
            product_id=product_id,
            product_name=product["name"],
            quantity=quantity
        )
    else:
        stock = stock_db[product_id]
        stock_db[product_id] = Stock(
            product_id=stock.product_id,
            product_name=stock.product_name,
            quantity=quantity
        )
    return stock_db[product_id]

@app.put("/inventory/{product_id}", response_model=Stock)
def update_inventory(product_id: int, stock_update: StockUpdate):
    """Update stock for a product"""
    print(f"Updating stock for product {product_id} to {stock_update.quantity}")
    
    if product_id not in stock_db:
        # Get product info from Product Service via gRPC
        product = grpc_client.get_product(product_id)
        if not product:
            raise HTTPException(status_code=404, detail="Product not found")
        
        stock_db[product_id] = Stock(
            product_id=product_id,
            product_name=product["name"],
            quantity=stock_update.quantity
        )
    else:
        current = stock_db[product_id]
        stock_db[product_id] = Stock(
            product_id=current.product_id,
            product_name=current.product_name,
            quantity=stock_update.quantity
        )
    
    return stock_db[product_id]

@app.get("/orders-summary")
def get_orders_summary():
    """Get orders summary from Order Service via gRPC"""
    orders = grpc_client.list_orders()
    total_orders = len(orders)
    total_quantity = sum(order["quantity"] for order in orders)
    total_revenue = sum(order["total_price"] for order in orders)
    
    return {
        "total_orders": total_orders,
        "total_items_sold": total_quantity,
        "total_revenue": total_revenue,
        "orders": orders
    }

# Export for gRPC access
def get_stock_db():
    return stock_db
