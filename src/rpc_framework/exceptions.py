from typing import Optional
from rpc_framework.types import RPCError, JSONValue, RpcResponse, IDType
from django.http import HttpResponse
from enum import IntEnum

class RpcErrorCode(IntEnum):
    PARSE_ERROR = -32700
    INVALID_REQUEST = -32600
    METHOD_NOT_FOUND = -32601
    INVALID_PARAMS = -32602
    INTERNAL_ERROR = -32603

class RpcException(Exception):

    def __init__(self, code: int, message: str, data: Optional[JSONValue] = None):
        super().__init__(f"[{code}] {message}")
        self.error = RPCError(code, message, data)

    def to_response(self, id: IDType):
        response = RpcResponse(id=id,error=self.error)
        return HttpResponse(response.to_json(), content_type="application/json", status=200)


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
