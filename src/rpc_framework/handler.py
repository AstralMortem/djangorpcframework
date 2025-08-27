import inspect
import json
from typing import Any, Callable, List
from django.http import HttpRequest, HttpResponse, JsonResponse
from rpc_framework.settings import settings
from rpc_framework.types import ProcedureInfo, RpcNotification, RpcRequest, RpcRequestType, RpcResponse
from rpc_framework.exceptions import RpcException, RpcMethodNotFoundError, RpcInvalidParamsError, RpcParseError, RpcInternalError

class BaseRpcHandler:

    content_type = 'application/json'

    def __init__(self, registry):
        self.registry = registry

    def loads(self, data: str) -> RpcRequestType | List[RpcRequestType]:
        raise NotImplementedError("Subclasses must implement this method")

    def dumps(self, data: RpcResponse | List[RpcResponse]) -> str:
        raise NotImplementedError("Subclasses must implement this method")

    
    def process_request(self, http_request: HttpRequest):
        try:
            body = http_request.body.decode(http_request.encoding or settings.DEFAULT_ENCODING)    
            rpc_requests = self.loads(body)

            # Check if request is batch
            if isinstance(rpc_requests, list):
                # Process every request
                responses = [self._process_single_request(rpc_request, http_request) for rpc_request in rpc_requests]
                # Remove notifications from response list
                responses = [r for r in responses if r is not None]
                result = self.dumps(responses)
                return HttpResponse(result, content_type=self.content_type, status=200)
            else:
                # Process signle request
                response = self._process_single_request(rpc_requests, http_request)
                # Return response if not notification
                if response is not None:
                    return HttpResponse(self.dumps(response), content_type=self.content_type, status=200)

        except RpcException as e:
            err_response = e.to_response(http_request)
            return JsonResponse(err_response.model_dump(exclude_none=True))
        

    def _process_single_request(self, rpc_request: RpcRequestType, http_request: HttpRequest):
        procedure = self.registry.get_procedure(rpc_request.method)
        if procedure is None:
            raise RpcMethodNotFoundError(f"Method with name '{rpc_request.method}' not found")
        
        try:
            # TODO: Add auth check
            val = self._execute(procedure, rpc_request, http_request)
            if isinstance(rpc_request, RpcRequest):
                return RpcResponse(
                    id = rpc_request.id,
                    result = val or {}
                )
            return None
        except TypeError as e:
            raise RpcInvalidParamsError("Invalid params", data=str(e))
        except Exception as e:
            raise RpcParseError("Parse error", data=str(e))


    def _execute(self, procedure: ProcedureInfo, rpc_request: RpcRequestType, http_request: HttpRequest) -> Any:
        sig = inspect.signature(procedure.func)
        params = list(sig.parameters.copy().values())
        have_request = False
        for p in params:
            if p.name == 'request' or p.annotation is HttpRequest or isinstance(p.default, HttpRequest):
                have_request = p.name
                break

        rpc_request_params = rpc_request.params.copy()

        if isinstance(rpc_request.params, list):
            if have_request:
                rpc_request_params = [http_request, *rpc_request_params]
            return procedure.func(*rpc_request_params)
        elif isinstance(rpc_request.params, dict):
            if have_request:
                rpc_request_params['request'] = http_request
            return procedure.func(**rpc_request_params)
        
        if rpc_request.params is None:
            if have_request:
                return procedure.func(http_request)
            return procedure.func()
        
        raise RpcInvalidParamsError("Invalid params, must be list or dict")



        
class JsonRpcHandler(BaseRpcHandler):

    def loads(self, data: str):
        payload = json.loads(data)
        try:
            if isinstance(payload, list):
                requests = []
                for r in payload:
                    if r.get("id", False):
                        requests.append(RpcRequest.model_validate(r))
                    else:
                        requests.append(RpcNotification.model_validate(r))
                return requests
            if payload.get("id", False):
                return RpcRequest.model_validate(payload)
            return RpcNotification.model_validate(payload)
        except Exception as e:
            raise RpcParseError("Parse error", data=str(e))
        
    def dumps(self, data: RpcResponse | List[RpcResponse]) -> str:
        if isinstance(data, list):
            response = [d.model_dump(exclude_none=True) for d in data]
        response = data.model_dump(exclude_none=True)
        return json.dumps(response)
        