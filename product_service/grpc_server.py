import grpc
from concurrent import futures
import store_pb2
import store_pb2_grpc

# In-memory database shared with main.py
products_db = {}
product_id_counter = 1

class ProductServicer(store_pb2_grpc.ProductServiceServicer):
    
    def GetProduct(self, request, context):
        """Get a single product by ID"""
        global products_db
        # Import from main to get shared database
        try:
            import main
            products_db = main.get_products_db()
        except:
            pass
            
        product_id = request.id
        if product_id in products_db:
            product = products_db[product_id]
            return store_pb2.ProductResponse(
                id=product.id,
                name=product.name,
                description=product.description,
                price=product.price
            )
        else:
            context.set_code(grpc.StatusCode.NOT_FOUND)
            context.set_details(f"Product {product_id} not found")
            return store_pb2.ProductResponse()
    
    def ListProducts(self, request, context):
        """List all products"""
        global products_db
        try:
            import main
            products_db = main.get_products_db()
        except:
            pass
            
        products = []
        for product in products_db.values():
            products.append(store_pb2.ProductResponse(
                id=product.id,
                name=product.name,
                description=product.description,
                price=product.price
            ))
        return store_pb2.ProductListResponse(products=products)
    
    def CreateProduct(self, request, context):
        """Create a new product"""
        global products_db, product_id_counter
        try:
            import main
            products_db = main.get_products_db()
            new_id = main.get_next_id()
        except:
            new_id = product_id_counter
            product_id_counter += 1
        
        from models import Product
        new_product = Product(
            id=new_id,
            name=request.name,
            description=request.description,
            price=request.price
        )
        products_db[new_id] = new_product
        
        return store_pb2.ProductResponse(
            id=new_product.id,
            name=new_product.name,
            description=new_product.description,
            price=new_product.price
        )

def serve():
    """Start the gRPC server"""
    server = grpc.server(futures.ThreadPoolExecutor(max_workers=10))
    store_pb2_grpc.add_ProductServiceServicer_to_server(ProductServicer(), server)
    server.add_insecure_port('[::]:50051')
    server.start()
    print("Product gRPC Server started on port 50051")
    server.wait_for_termination()

if __name__ == "__main__":
    serve()
