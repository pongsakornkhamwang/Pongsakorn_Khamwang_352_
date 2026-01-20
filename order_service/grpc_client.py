import grpc
import store_pb2
import store_pb2_grpc
import os

# Get Product Service host from environment variable
PRODUCT_SERVICE_HOST = os.getenv("PRODUCT_SERVICE_HOST", "product_service")
PRODUCT_SERVICE_PORT = os.getenv("PRODUCT_SERVICE_GRPC_PORT", "50051")

def get_product(product_id: int):
    """Get product from Product Service via gRPC"""
    try:
        channel = grpc.insecure_channel(f"{PRODUCT_SERVICE_HOST}:{PRODUCT_SERVICE_PORT}")
        stub = store_pb2_grpc.ProductServiceStub(channel)
        
        request = store_pb2.GetProductRequest(id=product_id)
        response = stub.GetProduct(request)
        
        if response.id == 0:
            return None
            
        return {
            "id": response.id,
            "name": response.name,
            "description": response.description,
            "price": response.price
        }
    except grpc.RpcError as e:
        print(f"gRPC Error: {e.code()} - {e.details()}")
        return None
    finally:
        channel.close()

def list_products():
    """List all products from Product Service via gRPC"""
    try:
        channel = grpc.insecure_channel(f"{PRODUCT_SERVICE_HOST}:{PRODUCT_SERVICE_PORT}")
        stub = store_pb2_grpc.ProductServiceStub(channel)
        
        request = store_pb2.Empty()
        response = stub.ListProducts(request)
        
        products = []
        for product in response.products:
            products.append({
                "id": product.id,
                "name": product.name,
                "description": product.description,
                "price": product.price
            })
        return products
    except grpc.RpcError as e:
        print(f"gRPC Error: {e.code()} - {e.details()}")
        return []
    finally:
        channel.close()
