import logging
import uuid
from contextvars import ContextVar
from fastapi import FastAPI, Request
from fastapi.responses import JSONResponse

request_id_ctx: ContextVar[str] = ContextVar("request_id", default="-")


class RequestIdFilter(logging.Filter):
    def filter(self, record: logging.LogRecord) -> bool:
        record.request_id = request_id_ctx.get()
        return True


handler = logging.StreamHandler()
handler.setFormatter(logging.Formatter("%(asctime)s [%(levelname)s] [req_id=%(request_id)s] %(message)s"))
handler.addFilter(RequestIdFilter())

logger = logging.getLogger("api")
logger.setLevel(logging.INFO)
logger.addHandler(handler)
logger.propagate = False

app = FastAPI()


class OrderNotFoundError(Exception):
    def __init__(self, order_id: int):
        self.order_id = order_id


@app.middleware("http")
async def add_request_id(request: Request, call_next):
    req_id = request.headers.get("X-Request-ID") or str(uuid.uuid4())
    request.state.request_id = req_id
    token = request_id_ctx.set(req_id)
    logger.info("%s %s started", request.method, request.url.path)
    try:
        response = await call_next(request)
    finally:
        request_id_ctx.reset(token)
    response.headers["X-Request-ID"] = req_id
    return response


@app.exception_handler(OrderNotFoundError)
async def order_not_found_handler(request: Request, exc: OrderNotFoundError):
    req_id = getattr(request.state, "request_id", "-")
    logger.warning("Order %s not found", exc.order_id)
    return JSONResponse(
        status_code=404,
        headers={"X-Request-ID": req_id},
        content={
            "error": "order_not_found",
            "message": f"Order {exc.order_id} does not exist",
            "request_id": req_id,
        },
    )


@app.exception_handler(Exception)
async def unhandled_error_handler(request: Request, exc: Exception):
    req_id = getattr(request.state, "request_id", "-")
    token = request_id_ctx.set(req_id)
    try:
        logger.exception("Unhandled error")
    finally:
        request_id_ctx.reset(token)
    return JSONResponse(
        status_code=500,
        headers={"X-Request-ID": req_id},
        content={
            "error": "internal_server_error",
            "message": "Something went wrong",
            "request_id": req_id,
        },
    )


@app.get("/orders/{order_id}")
async def get_order(order_id: int):
    if order_id != 1:
        raise OrderNotFoundError(order_id)
    logger.info("Fetched order %s", order_id)
    return {"order_id": order_id, "status": "paid"}


@app.get("/crash")
async def crash_route():
    raise RuntimeError("database connection lost")
