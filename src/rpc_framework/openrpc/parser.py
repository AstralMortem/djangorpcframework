import inspect
from typing import Callable
from django.http import HttpRequest
from django.urls import reverse
from rpc_framework import rpc
from rpc_framework.openrpc.types import Method, OpenRPC, Info, License, Contact, Server, ParamStructure, ContentDescriptor, Schema
from rpc_framework.settings import settings

class SchemaParser:
    
    rpc_endpoint_name = settings.RPC_ENDPOINT_NAME

    def __init__(self, request: HttpRequest):
        self.request = request
        self.schema = self._parse()

    def _parse(self):
        return OpenRPC(
            openrpc="1.3.2",
            info=self._parse_info(),
            servers=self._parse_servers(),
            methods=self._parse_methods(),
            externalDocs=None
        )
    
    def _parse_info(self):
        return Info(
            title=settings.OPENRPC_TITLE,
            version= settings.OPENRPC_VERSION,
            description=settings.OPENRPC_DESCRIPTION,
            termsOfService=settings.OPENRPC_TERMS_OF_SERVICE,
            license=License.model_validate(settings.OPENRPC_LICENSE) if settings.OPENRPC_LICENSE else None,
            contact=Contact.model_validate(settings.OPENRPC_CONTACT) if settings.OPENRPC_CONTACT else None
        )
    
    def _parse_servers(self):
        servers = [Server.model_validate(server) for server in settings.OPENRPC_SERVERS]
        servers.append(
            Server(
                name="default",
                url=self.request.build_absolute_uri(reverse(self.rpc_endpoint_name))
            )
        )
        return servers
    
    def _parse_methods(self):
        methods = []
        for procedure in rpc.procedures:
            methods.append(Method(
                    name=procedure.name,
                    summary=getattr(procedure.func, '_openrpc_summary', procedure.func.__doc__),
                    tags=getattr(procedure.func, '_openrpc_tags', None),
                    description=getattr(procedure.func, '_openrpc_description', None),
                    deprecated=getattr(procedure.func, '_openrpc_deprecated', None),
                    params=getattr(procedure.func, '_openrpc_params', self._parse_params(procedure.func)),
                    result=getattr(procedure.func, '_openrpc_result', self._parse_result(procedure.func)),
                    param_structure=ParamStructure.EITHER,
                ))
                
        return methods
    
    def _parse_params(self, func: Callable):
        params = []
        sig = inspect.signature(func)
        sig_params = list(sig.parameters.copy().values())
        for param in sig_params:
            params.append(
                ContentDescriptor(
                    name=param.name,
                    required=param.default == inspect.Parameter.empty or param.default is None,
                    schema=Schema(
                        type=self._python_type_to_openrpc_type(param.annotation)
                    )
                )
            )
        return params
    
    def _parse_result(self, func: Callable):
        sig = inspect.signature(func)
        return ContentDescriptor(
            name="result",
            schema=Schema(
                type=self._python_type_to_openrpc_type(sig.return_annotation)
            )
        )

    def _python_type_to_openrpc_type(self, t: any):
        if isinstance(t, list):
            return "array"
        elif isinstance(t, dict):
            return "object"
        elif isinstance(t, int):
            return "integer"
        elif isinstance(t, float):
            return "number"
        elif isinstance(t, bool):
            return "boolean"
        else:
            return "string"
