from typing import Callable, Dict, List, Optional
from rpc_framework.handler import BaseRpcHandler
from rpc_framework.types import ProcedureInfo
from django.views.decorators.csrf import csrf_exempt
from django.views.decorators.http import require_POST
from rpc_framework.settings import settings
from django.utils.module_loading import import_string

class Registry:
    def __init__(self):
        self._registry: Dict[str, ProcedureInfo] = {}
        self.handler = self._load_handler()

    def _load_handler(self):
        klass = import_string(settings.HANDLER_CLASS)
        if not issubclass(klass, BaseRpcHandler):
            raise ValueError("HANDLER_CLASS must be a subclass of BaseRpcHandler")
        return klass(self)


    def register(self, _func = None, *, name: Optional[str] = None, authentication_classes: List = [], permission_classes: List = []):
        def decorator(func: Callable):
            func_name = name or func.__name__
            info = ProcedureInfo(func=func, name=func_name, authentication_classes=authentication_classes, permission_classes=permission_classes)

            if func_name in self._registry:
                raise ValueError(f"Procedure with name {name} already exists")
            self._registry[func_name] = info

        if _func is None:
            return decorator
        else:
            return decorator(_func)
    
    def get_procedure(self, name: str) -> ProcedureInfo:
        return self._registry.get(name)
    
    @property
    def procedures(self):
        return list(self._registry.values())
    
    @property
    def view(self):
        return csrf_exempt(require_POST(self.handler.process_request))
    

rpc = Registry()