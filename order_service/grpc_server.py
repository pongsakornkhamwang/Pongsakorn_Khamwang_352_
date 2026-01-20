import grpc
from concurrent import futures
import store_pb2
import store_pb2_grpc

# Reference to orders database (will be set by main.py)
orders_db = {}

class OrderServicer(store_pb2_grpc.OrderServiceServicer):
    
    def GetOrder(self, request, context):
        """Get a single order by ID"""
        global orders_db
        try:
            import main
            orders_db = main.get_orders_db()
        except:
            pass
            
        order_id = request.id
        if order_id in orders_db:
            order = orders_db[order_id]
            return store_pb2.OrderResponse(
                id=order.id,
                product_id=order.product_id,
                product_name=order.product_name,
                quantity=order.quantity,
                total_price=order.total_price,
                status=order.status
            )
        else:
            context.set_code(grpc.StatusCode.NOT_FOUND)
            context.set_details(f"Order {order_id} not found")
            return store_pb2.OrderResponse()
    
    def CreateOrder(self, request, context):
        """Create a new order"""
        global orders_db
        try:
            import main
            orders_db = main.get_orders_db()
            new_order = main.create_order_internal(request.product_id, request.quantity)
            if new_order:
                return store_pb2.OrderResponse(
                    id=new_order.id,
                    product_id=new_order.product_id,
                    product_name=new_order.product_name,
                    quantity=new_order.quantity,
                    total_price=new_order.total_price,
                    status=new_order.status
                )
        except Exception as e:
            context.set_code(grpc.StatusCode.INTERNAL)
            context.set_details(str(e))
        return store_pb2.OrderResponse()
    
    def ListOrders(self, request, context):
        """List all orders"""
        global orders_db
        try:
            import main
            orders_db = main.get_orders_db()
        except:
            pass
            
        orders = []
        for order in orders_db.values():
            orders.append(store_pb2.OrderResponse(
                id=order.id,
                product_id=order.product_id,
                product_name=order.product_name,
                quantity=order.quantity,
                total_price=order.total_price,
                status=order.status
            ))
        return store_pb2.OrderListResponse(orders=orders)

def serve():
    """Start the gRPC server"""
    server = grpc.server(futures.ThreadPoolExecutor(max_workers=10))
    store_pb2_grpc.add_OrderServiceServicer_to_server(OrderServicer(), server)
    server.add_insecure_port('[::]:50052')
    server.start()
    print("Order gRPC Server started on port 50052")
    server.wait_for_termination()

if __name__ == "__main__":
    serve()
