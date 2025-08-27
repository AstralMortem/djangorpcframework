
import inspect
from typing import Callable, List, Optional

from django.http import HttpRequest
from rpc_framework.settings import settings
from rpc_framework.rpc import rpc
from rpc_framework.utils import import_class_list
from functools import wraps

_PROCEDURE_LABEL = '_rpc_procedure'

def procedure(
        _func = None,
        *,
        name: Optional[str] = None,
        authentication_classes: List = [],
        permission_classes: List = []):
    
    def wrapper(func: Callable):
        @wraps(func)
        def decorator(*args, **kwargs):
            return func
        
        setattr(decorator, '_rpc_name', name or func.__name__)
        setattr(decorator, '_rpc_authentication_classes', authentication_classes)
        setattr(decorator, '_rpc_permission_classes', permission_classes)
        setattr(decorator, _PROCEDURE_LABEL, True)
        return decorator
    
    if _func is None:
        return wrapper
    else:
        return wrapper(_func)


class NamespaceMeta(type):
    def __new__(cls, name, bases, attrs):
        new_class = super().__new__(cls, name, bases, attrs)
        namespace_name = getattr(new_class, 'namespace', None)

        for _, attr_value in attrs.items():
            if hasattr(attr_value, _PROCEDURE_LABEL):
                procedure_name = f"{namespace_name}.{getattr(attr_value, '_rpc_name', attr_value.__name__)}"
                authentication_classes = getattr(attr_value, '_rpc_authentication_classes', getattr(new_class, 'authentication_classes', []))
                permission_classes = getattr(attr_value, '_rpc_permission_classes', getattr(new_class, 'permission_classes', []))
                rpc.register(
                    _func=new_class.__replace_signature(attr_value),
                    name=procedure_name, 
                    authentication_classes=authentication_classes,
                    permission_classes=permission_classes)
        
        return new_class

    
    def __replace_signature(self, func: Callable):
        old_signature = inspect.signature(func)

        if 'self' not in old_signature.parameters:
            raise TypeError("Procedure must have 'self' parameter")
        
        params = list(old_signature.parameters.copy().values())[1:]
        new_signature = inspect.Signature(list(params))
        


        def wrapper(*args, **kwargs):
            return func(self, *args, **kwargs)
        setattr(wrapper, '__signature__', new_signature)
        setattr(wrapper, "__self__", self)
        return wrapper
            

class Namespace(metaclass=NamespaceMeta):
    namespace = None
    request: HttpRequest = None
    authentication_classes = import_class_list(settings.DEFAULT_AUTHENTICATION_CLASSES)
    permission_classes = import_class_list(settings.DEFAULT_PERMISSION_CLASSES)
