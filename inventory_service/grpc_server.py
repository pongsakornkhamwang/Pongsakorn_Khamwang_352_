import grpc
from concurrent import futures
import store_pb2
import store_pb2_grpc

# Reference to stock database (will be set by main.py)
stock_db = {}

class InventoryServicer(store_pb2_grpc.InventoryServiceServicer):
    
    def GetStock(self, request, context):
        """Get stock for a product"""
        global stock_db
        try:
            import main
            stock_db = main.get_stock_db()
        except:
            pass
            
        product_id = request.product_id
        if product_id in stock_db:
            stock = stock_db[product_id]
            return store_pb2.StockResponse(
                product_id=stock.product_id,
                product_name=stock.product_name,
                quantity=stock.quantity
            )
        else:
            context.set_code(grpc.StatusCode.NOT_FOUND)
            context.set_details(f"Stock for product {product_id} not found")
            return store_pb2.StockResponse()
    
    def UpdateStock(self, request, context):
        """Update stock for a product"""
        global stock_db
        try:
            import main
            stock_db = main.get_stock_db()
            updated = main.update_stock_internal(request.product_id, request.quantity)
            if updated:
                return store_pb2.StockResponse(
                    product_id=updated.product_id,
                    product_name=updated.product_name,
                    quantity=updated.quantity
                )
        except Exception as e:
            context.set_code(grpc.StatusCode.INTERNAL)
            context.set_details(str(e))
        return store_pb2.StockResponse()
    
    def ListStock(self, request, context):
        """List all stock"""
        global stock_db
        try:
            import main
            stock_db = main.get_stock_db()
        except:
            pass
            
        stocks = []
        for stock in stock_db.values():
            stocks.append(store_pb2.StockResponse(
                product_id=stock.product_id,
                product_name=stock.product_name,
                quantity=stock.quantity
            ))
        return store_pb2.StockListResponse(stocks=stocks)

def serve():
    """Start the gRPC server"""
    server = grpc.server(futures.ThreadPoolExecutor(max_workers=10))
    store_pb2_grpc.add_InventoryServiceServicer_to_server(InventoryServicer(), server)
    server.add_insecure_port('[::]:50053')
    server.start()
    print("Inventory gRPC Server started on port 50053")
    server.wait_for_termination()

if __name__ == "__main__":
    serve()
