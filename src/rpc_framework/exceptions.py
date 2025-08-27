import json
from typing import Dict, List, Optional
from enum import IntEnum
from rpc_framework.settings import settings
from rpc_framework.types import RpcError, RpcResponse
from django.http import HttpRequest


class RpcErrorCode(IntEnum):
    PARSE_ERROR = -32700
    INVALID_REQUEST = -32600
    METHOD_NOT_FOUND = -32601
    INVALID_PARAMS = -32602
    INTERNAL_ERROR = -32603

class RpcException(Exception):

    def __init__(self, code: int, message: str, data: Optional[Dict | List | str] = None):
        super().__init__(f"[{code}] {message}")
        self.error = RpcError(code=code, message=message, data=data)

    def to_response(self, request: HttpRequest) -> RpcResponse:
        id_ = json.loads(request.body.decode(request.encoding or settings.DEFAULT_ENCODING)).get("id", None)
        if id_ is not None:
            return RpcResponse(
                id=id_,
                error=self.error
            )
        return None

class RpcParseError(RpcException):
    def __init__(self, message = "Parse error", data = None):
        super().__init__(RpcErrorCode.PARSE_ERROR, message, data)


class RpcInvalidRequestError(RpcException):
    def __init__(self, message = "Invalid Request", data = None):
        super().__init__(RpcErrorCode.INVALID_REQUEST, message, data)


class RpcMethodNotFoundError(RpcException):
    def __init__(self, message = "Method not found", data = None):
        super().__init__(RpcErrorCode.METHOD_NOT_FOUND, message, data)


class RpcInvalidParamsError(RpcException):
    def __init__(self, message = "Invalid params", data = None):
        super().__init__(RpcErrorCode.INVALID_PARAMS, message, data)


class RpcInternalError(RpcException):
    def __init__(self, message = "Internal error", data = None):
        super().__init__(RpcErrorCode.INTERNAL_ERROR, message, data)
