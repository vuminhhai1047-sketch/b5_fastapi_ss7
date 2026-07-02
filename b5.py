from fastapi import FastAPI, HTTPException, Request, status
from fastapi.responses import JSONResponse
from fastapi.exceptions import RequestValidationError
from datetime import datetime
from typing import Any

app = FastAPI()

orders_db = [
    {"id": 1, "code": "SP001", "status": "PENDING"},
    {"id": 2, "code": "SP002", "status": "DELIVERED"}
]

def unified_response(
    request: Request,
    status_code: int,
    message: str,
    data: Any = None,
    error: Any = None
):
    return JSONResponse(
        status_code=status_code,
        content={
            "statusCode": status_code,
            "message": message,
            "data": data,
            "error": error,
            "timestamp": datetime.now().isoformat(),
            "path": request.url.path
        }
    )

@app.exception_handler(HTTPException)
async def http_exception_handler(request: Request, exc: HTTPException):
    return unified_response(
        request=request,
        status_code=exc.status_code,
        message=exc.detail,
        error="Business Logic Error"
    )

@app.exception_handler(RequestValidationError)
async def validation_exception_handler(request: Request, exc: RequestValidationError):
    return unified_response(
        request=request,
        status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
        message="Dữ liệu đầu vào không hợp lệ",
        error=exc.errors()
    )
    
@app.exception_handler(Exception)
async def generic_exception_handler(request: Request, exc: Exception):
    return unified_response(
        request=request,
        status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
        message="Hệ thống đang gặp sự cố bất ngờ",
        error=str(exc)
    )

@app.delete("/orders/{order_id}")
async def cancel_order(request: Request, order_id: int):
    order = next((o for o in orders_db if o["id"] == order_id), None)

    if not order:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND, 
            detail=f"Không tìm thấy đơn hàng có ID {order_id}"
        )

    if order["status"] == "DELIVERED":
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST, 
            detail="Không thể hủy đơn hàng đã giao thành công"
        )

    order["status"] = "CANCELLED"
    
    return unified_response(
        request=request,
        status_code=status.HTTP_200_OK,
        message="Hủy đơn hàng thành công",
        data=order
    )