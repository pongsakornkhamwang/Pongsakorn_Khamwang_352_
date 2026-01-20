from fastapi import FastAPI, HTTPException
from models import Product, ProductCreate, ProductUpdate
from typing import List
import threading
import grpc_server

app = FastAPI(title="Product Service", version="1.0.0")

# In-memory database
products_db: dict[int, Product] = {}
product_id_counter = 1

@app.on_event("startup")
async def startup_event():
    """Start gRPC server in background thread"""
    grpc_thread = threading.Thread(target=grpc_server.serve, daemon=True)
    grpc_thread.start()
    print("gRPC server started on port 50051")

@app.get("/")
def root():
    return {"service": "Product Service", "status": "running"}

@app.get("/health")
def health_check():
    return {"status": "healthy"}

@app.get("/products", response_model=List[Product])
def list_products():
    """Get all products"""
    return list(products_db.values())

@app.get("/products/{product_id}", response_model=Product)
def get_product(product_id: int):
    """Get product by ID"""
    if product_id not in products_db:
        raise HTTPException(status_code=404, detail="Product not found")
    return products_db[product_id]

@app.post("/products", response_model=Product, status_code=201)
def create_product(product: ProductCreate):
    """Create a new product"""
    global product_id_counter
    new_product = Product(
        id=product_id_counter,
        name=product.name,
        description=product.description,
        price=product.price
    )
    products_db[product_id_counter] = new_product
    product_id_counter += 1
    return new_product

@app.put("/products/{product_id}", response_model=Product)
def update_product(product_id: int, product: ProductUpdate):
    """Update an existing product"""
    if product_id not in products_db:
        raise HTTPException(status_code=404, detail="Product not found")
    
    existing = products_db[product_id]
    update_data = product.model_dump(exclude_unset=True)
    
    updated_product = Product(
        id=existing.id,
        name=update_data.get("name", existing.name),
        description=update_data.get("description", existing.description),
        price=update_data.get("price", existing.price)
    )
    products_db[product_id] = updated_product
    return updated_product

@app.delete("/products/{product_id}")
def delete_product(product_id: int):
    """Delete a product"""
    if product_id not in products_db:
        raise HTTPException(status_code=404, detail="Product not found")
    del products_db[product_id]
    return {"message": "Product deleted successfully"}

# Export for gRPC access
def get_products_db():
    return products_db

def get_next_id():
    global product_id_counter
    current = product_id_counter
    product_id_counter += 1
    return current
