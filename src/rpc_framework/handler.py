

import json
from typing import List
from django.http import HttpRequest, HttpResponse
from rpc_framework.settings import settings
from rpc_framework.types import RpcNotification, RpcRequest, RpcRequestType, RpcResponse
from rpc_framework.exceptions import RpcException, RpcMethodNotFoundError, RpcInvalidParamsError, RpcParseError, RpcInternalError

class BaseRpcHandler:

    content_type = 'application/json'

    def __init__(self, registry):
        self.registry = registry

    def loads(self, data: str) -> RpcRequestType | List[RpcRequestType]:
        raise NotImplementedError("Subclasses must implement this method")

    def dumps(self, data: RpcResponse | List[RpcResponse]) -> str:
        raise NotImplementedError("Subclasses must implement this method")

    
    def process_request(self, request: HttpRequest):
        try:
            body = request.body.decode(request.encoding or settings.DEFAULT_ENCODING)    
            rpc_requests = self.loads(body)

            # Check if request is batch
            if isinstance(rpc_requests, list):
                # Process every requests
                responses = [self._process_single_request(rpc_request, request) for rpc_request in rpc_requests]
                # Remove notifications response and dumps it to str
                result = self.dumps([r for r in responses if r is not None])
                return HttpResponse(result, content_type=self.content_type, status=200)
            
            response = self._process_single_request(rpc_requests, request)
            if response is not None:
                return HttpResponse(self.dumps(response), content_type=self.content_type, status=200)

        except RpcException as e:
            if body:
                request_id = json.loads(body).get('id', None)
                return e.to_response(request_id)
            # return HttpResponse('{}')
    
    def _process_single_request(self, rpc_request: RpcRequest, http_request: HttpRequest):
        procedure = self.registry.get_procedure(rpc_request.method)
        if procedure is None:
            raise RpcMethodNotFoundError(f"Method with name '{rpc_request.method}' not found")
        try:
            # TODO: Add auth check
            value = procedure.execute(rpc_request, http_request) 

            # Dont reply to notifications request
            if(rpc_request.id is None):
                return None
                  
            return RpcResponse(
                id=rpc_request.id,
                result=value or {}
            )
        except TypeError as e:
            raise RpcInvalidParamsError("Invalid params", data=str(e))
        except Exception as e:
            raise RpcParseError("Parse error", data=str(e))
        
class JsonRpcHandler(BaseRpcHandler):

    def loads(self, data: str):
        instance = json.loads(data)
        try:
            if isinstance(instance, list):
                responses = []
                for r in instance:
                    if r.get("id", False) is False:
                        responses.append(RpcRequest.from_dict(r))
                    else:
                        responses.append(RpcNotification.from_dict(r))
                return responses
            else:
                if instance.get("id", False) is False:
                    return RpcNotification.from_dict(instance)
                return RpcRequest.from_dict(instance)
        except Exception as e:
            raise RpcParseError("Parse error", data=str(e))
        
    def dumps(self, data: RpcResponse | List[RpcResponse]) -> str:
        if isinstance(data, list):
            response = [d.to_dict() for d in data]
        response = data.to_dict()
        return json.dumps(response)
        