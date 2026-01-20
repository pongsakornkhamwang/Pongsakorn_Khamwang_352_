# Microservices Mini Store

โปรเจ็คร้านค้าขนาดจิ๋วแบบ Microservices ด้วย FastAPI + gRPC + Docker

## Architecture

```
┌─────────────────────────────────────────────────────────────────┐
│                        Docker Compose                            │
│                                                                  │
│  ┌──────────────────┐  ┌──────────────────┐  ┌──────────────────┐│
│  │ Product Service  │  │  Order Service   │  │Inventory Service ││
│  │   REST: 8001     │  │   REST: 8002     │  │   REST: 8003     ││
│  │   gRPC: 50051    │◄─┤   gRPC: 50052    │◄─┤   gRPC: 50053    ││
│  └──────────────────┘  └──────────────────┘  └──────────────────┘│
│                              │                       │           │
│                              └───────────────────────┘           │
│                            gRPC Communication                    │
└─────────────────────────────────────────────────────────────────┘
```

## Services

| Service | REST Port | gRPC Port | Description |
|---------|-----------|-----------|-------------|
| Product Service | 8001 | 50051 | จัดการข้อมูลสินค้า (CRUD) |
| Order Service | 8002 | 50052 | จัดการคำสั่งซื้อ - เรียก Product via gRPC |
| Inventory Service | 8003 | 50053 | จัดการสต๊อก - เรียก Product/Order via gRPC |

## Quick Start

```bash
# Build and start all services
docker-compose up --build

# Stop services
docker-compose down
```

## API Endpoints

### Product Service (http://localhost:8001)
- `GET /products` - List all products
- `GET /products/{id}` - Get product by ID
- `POST /products` - Create product
- `PUT /products/{id}` - Update product
- `DELETE /products/{id}` - Delete product

### Order Service (http://localhost:8002)
- `GET /orders` - List all orders
- `GET /orders/{id}` - Get order by ID
- `POST /orders` - Create order (calls Product Service via gRPC)

### Inventory Service (http://localhost:8003)
- `GET /inventory` - List all inventory
- `GET /inventory/{product_id}` - Get stock by product
- `PUT /inventory/{product_id}` - Update stock
- `GET /orders-summary` - Get orders summary (calls Order Service via gRPC)

## Example Usage

```bash
# 1. Create a product
curl -X POST http://localhost:8001/products \
  -H "Content-Type: application/json" \
  -d '{"name": "iPhone 15", "description": "Apple smartphone", "price": 35000}'

# 2. Create an order (uses gRPC to get product info)
curl -X POST http://localhost:8002/orders \
  -H "Content-Type: application/json" \
  -d '{"product_id": 1, "quantity": 2}'

# 3. Update inventory
curl -X PUT http://localhost:8003/inventory/1 \
  -H "Content-Type: application/json" \
  -d '{"quantity": 100}'

# 4. Get orders summary (uses gRPC to call Order Service)
curl http://localhost:8003/orders-summary
```

## Tech Stack

- **FastAPI** - REST API framework
- **gRPC** - Inter-service communication
- **Docker Compose** - Container orchestration
- **Python 3.11** - Runtime
