import pytest
import asyncio
from pydantic import ValidationError
from rpc_framework.types import (  
    RpcNotification,
    RpcRequest,
    RpcResponse,
    RpcError,
    ProcedureInfo,
    _JSONRPC_VERSION,
)


def test_rpcnotification_valid():
    notif = RpcNotification(method="sum", params=[1, 2])
    assert notif.jsonrpc == _JSONRPC_VERSION
    assert notif.method == "sum"
    assert notif.params == [1, 2]


def test_rpcnotification_invalid_method():
    with pytest.raises(ValidationError):
        RpcNotification(method="rpc.internal", params=None)


# def test_rpcnotification_invalid_jsonrpc():
#     with pytest.raises(ValidationError):
#         RpcNotification(jsonrpc="1.0", method="sum")


def test_rpcrequest_valid():
    req = RpcRequest(method="subtract", params={"a": 5, "b": 2}, id=1)
    assert req.jsonrpc == _JSONRPC_VERSION
    assert req.id == 1
    assert req.method == "subtract"


def test_rpcrequest_inherits_notification():
    req = RpcRequest(method="echo", id="abc")
    assert isinstance(req, RpcNotification)
    assert req.method == "echo"
    assert req.id == "abc"


def test_rpcresponse_with_result():
    resp = RpcResponse(id=1, result={"value": 42})
    assert resp.jsonrpc == _JSONRPC_VERSION
    assert resp.result == {"value": 42}
    assert resp.error is None


def test_rpcresponse_with_error():
    err = RpcError(code=-32601, message="Method not found")
    resp = RpcResponse(id="123", error=err)
    assert resp.jsonrpc == _JSONRPC_VERSION
    assert resp.error.code == -32601
    assert resp.result is None


def test_rpcresponse_both_result_and_error_invalid():
    with pytest.raises(ValidationError):
        RpcResponse(id=1, result=42, error=RpcError(code=-1, message="bad"))


def test_rpcresponse_neither_result_nor_error_invalid():
    with pytest.raises(ValidationError):
        RpcResponse(id=1)


def test_procedureinfo_with_sync_func():
    def myfunc(x): return x
    info = ProcedureInfo(func=myfunc, name="test")
    assert info.func(5) == 5



def test_procedureinfo_with_async_func():
    async def myasync(x): return x + 1
    info = ProcedureInfo(func=myasync, name="test_async")

    # since it's wrapped with async_to_sync, it should now be sync
    result = info.func(5)
    assert result == 6
    assert not asyncio.iscoroutinefunction(info.func)


def test_rpcerror_initialization():
    err = RpcError(code=-32000, message="Server error", data={"extra": "info"})
    assert err.code == -32000
    assert err.message == "Server error"
    assert err.data == {"extra": "info"}
