from dataclasses import dataclass, field, asdict
import inspect
import json
from typing import Any, Self, Union, List, Dict, Optional, Mapping, Sequence, Callable

from django.http import HttpRequest
from rpc_framework.utils import strip_none
from asgiref.sync import async_to_sync, iscoroutinefunction

_JSONRPC_VERSION = "2.0"

ParamsType = Union[List, Dict]
IDType = Optional[Union[int, str]]
JSONValue = Union[str, int, float, bool, None, Mapping[str, Any], Sequence[Any]]
RpcRequestType = Union["RpcRequest", "RpcNotification"]





@dataclass(frozen=True)
class RpcNotification:
    jsonrpc: str = field(default=_JSONRPC_VERSION, init=False)
    method: str = field()
    params: ParamsType = field(default=None)

    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> Self:
        if data.get("jsonrpc") != _JSONRPC_VERSION:
            raise ValueError(f"Invalid JSON-RPC version: {data.get('jsonrpc')}")
        return cls(method=data["method"], params=data.get("params"), id=data.get("id"))
    

    def __post_init__(self):
        if not isinstance(self.method, str) or not self.method:
            raise ValueError(f"Invalid method name: {self.method}")
        if self.params is not None and not isinstance(self.params, (List, Dict)):
            raise TypeError("params must be a list or dict")
        
    def to_dict(self) -> Dict[str, Any]:
        payload = {"jsonrpc": _JSONRPC_VERSION, "method": self.method}
        if self.params:
            payload["params"] = self.params
        return payload
    
    def to_json(self, *, indent: Optional[int] = None) -> str:
        return json.dumps(self.to_dict(), separators=None if indent else (",", ":"), indent=indent)
    
@dataclass(frozen=True)
class RpcRequest(RpcNotification):
    id: IDType = field(default=None)

    def to_dict(self):
        payload = super().to_dict()
        if self.id is not None:
            payload["id"] = self.id
        else:
            payload["id"] = None
        return payload
    
    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> Self:
        if data.get("jsonrpc") != _JSONRPC_VERSION:
            raise ValueError(f"Invalid JSON-RPC version: {data.get('jsonrpc')}")
        return cls(method=data["method"], params=data.get("params"), id=data.get("id"))
    

@dataclass(frozen=True)
class RPCError:
    code: int
    message: str
    data: Optional[JSONValue] = None

    def __post_init__(self):
        if not isinstance(self.code, int):
            raise TypeError("RPCError.code must be int")
        if not isinstance(self.message, str):
            raise TypeError("RPCError.message must be str")
        
@dataclass(frozen=True)
class RpcResponse:
    jsonrpc: str = field(default=_JSONRPC_VERSION, init=False)
    id: IDType = field()
    result: Optional[JSONValue] = None
    error: Optional[RPCError] = None

    def __post_init__(self):
        if (self.result is None) == (self.error is None):
            raise ValueError("RpcResponse must have exactly one of result or error")
    
    def to_dict(self) -> Dict[str, Any]:
        payload = {"jsonrpc": _JSONRPC_VERSION, "id": self.id}
        if self.error is not None:
            payload["error"] = strip_none(asdict(self.error))
        else:
            payload["result"] = self.result
        return payload

    def to_json(self, *, indent: Optional[int] = None) -> str:
        return json.dumps(self.to_dict(), separators=None if indent else (",", ":"), indent=indent)

    @classmethod
    def from_dict(cls, data: Mapping[str, Any]) -> Self:
        if data.get("jsonrpc") != _JSONRPC_VERSION:
            raise ValueError(f"Invalid JSON-RPC version: {data.get('jsonrpc')}")
        err = data.get("error")
        return RpcResponse(
            id = data.get('id'),
            result = data.get('result') if err is None else None,
            error = RPCError(**err) if err is not None else None
        )
    

@dataclass
class ProcedureInfo:
    func: Callable
    name: str
    authentication_classes: List = field(default_factory=list)
    permission_classes: List = field(default_factory=list)

    def __post_init__(self):
        if not callable(self.func):
            raise TypeError("ProcedureInfo.func must be callable")
        
        #TODO: check other params

        # Convert async function to sync
        if iscoroutinefunction(self.func):
            self.func = async_to_sync(self.func)

    def execute(self, rpc_request: RpcRequest, http_request: HttpRequest) -> Any:
        if rpc_request.params is None:
            params = None
        else:
            params = rpc_request.params.copy()

        signature = inspect.signature(self.func)
        http_request_needed = 'request' in signature.parameters

        if hasattr(self.func, "__self__") and self.func.__self__ is not None:
            setattr(self.func.__self__, "request", http_request)

        
        if isinstance(params, dict):
            if http_request_needed:
                params['request'] = http_request
            return self.func(**params)
        elif isinstance(params, list):
            if http_request_needed:
                params.append(http_request)
            return self.func(*params)
        
        if params is None:
            if http_request_needed:
                return self.func(http_request)
            else:
                return self.func()
        
    

