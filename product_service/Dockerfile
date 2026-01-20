FROM python:3.11-slim

WORKDIR /app

# Install dependencies
COPY product_service/requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# Copy proto files and generate Python code
COPY protos/store.proto ./protos/
RUN python -m grpc_tools.protoc -I./protos --python_out=. --grpc_python_out=. ./protos/store.proto

# Copy application code
COPY product_service/*.py .

# Expose ports
EXPOSE 8001
EXPOSE 50051

# Run the application
CMD ["uvicorn", "main:app", "--host", "0.0.0.0", "--port", "8001"]
