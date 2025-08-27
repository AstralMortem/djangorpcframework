from typing import Any, Self,  Union, List, Dict, Optional, Mapping, Sequence, Callable
from pydantic import BaseModel, Field, ValidationError, field_validator, model_validator
from asgiref.sync import async_to_sync, iscoroutinefunction




_JSONRPC_VERSION = "2.0"

ParamsType = Union[List, Dict]
IDType = Optional[Union[int, str]]
JSONValue = Union[str, int, float, bool, None, Mapping[str, Any], Sequence[Any]]
RpcRequestType = Union["RpcRequest", "RpcNotification"]



class RpcNotification(BaseModel):
    jsonrpc: str = Field(default=_JSONRPC_VERSION, init=False)
    method: str = Field()
    params: ParamsType = Field(default=None)

    @field_validator("method", mode="after")
    def validate_method(cls, v: str) -> str:
        if v.startswith("rpc."):
            raise ValidationError("Invalid method name")
        return v
    
    @field_validator("jsonrpc", mode="after")
    def validate_jsonrpc(cls, v: str) -> str:
        if v != _JSONRPC_VERSION:
            raise ValidationError(f"Invalid jsonrpc version: {v}")
        return v


class RpcRequest(RpcNotification):
    id: IDType = Field()

class RpcError(BaseModel):
    code: int
    message: str
    data: Optional[JSONValue] = None


class RpcResponse(BaseModel):
    jsonrpc: str = Field(default=_JSONRPC_VERSION, init=False)
    id: IDType = Field()
    result: Optional[JSONValue] = None
    error: Optional[RpcError] = None

    @model_validator(mode="after")
    @classmethod
    def check_result_or_error(cls, data: Self):
        if (data.result is None) == (data.error is None):
            raise ValidationError("RpcResponse must have exactly one of result or error")
        return data
    

class ProcedureInfo(BaseModel):
    func: Callable
    name: str
    authentication_classes: List = Field(default_factory=list)
    permission_classes: List = Field(default_factory=list)
    
    @field_validator("func", mode="before")
    def validate_func(cls, v: Callable) -> Callable:
        if iscoroutinefunction(v):
            return async_to_sync(v)
        return v


