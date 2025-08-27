from functools import wraps
from typing import Callable, List, Optional, Union, TypedDict, Unpack, NotRequired
from rpc_framework.openrpc.types import Tag, ParamStructure, ExternalDocumentation, ContentDescriptor, Reference, Server, Error, Link, ExamplePairing

class SchemaType(TypedDict):
    tags: Optional[List[Tag]] = NotRequired, 
    summary: Optional[str] = NotRequired,
    description: Optional[str] = NotRequired,
    external_docs: Optional[ExternalDocumentation] = NotRequired,
    params: Optional[List[Union[ContentDescriptor, Reference]]] = NotRequired,
    result: Optional[Union[ContentDescriptor, Reference]] = NotRequired,
    deprecated: bool = False,
    servers: Optional[List[Union[Server, Reference]]] = NotRequired,
    errors: Optional[List[Union[Error, Reference]]] = NotRequired,
    links: Optional[List[Union[Link, Reference]]] = NotRequired,
    param_structure: ParamStructure = ParamStructure.EITHER,
    examples: Optional[List[Union[ExamplePairing, Reference]]] = NotRequired


def extend_schema(**kwargs: Unpack[SchemaType]):
    def decorator(func: Callable):
        for k, v in kwargs.items():
            setattr(func, f"_openrpc_{k}", v)
        return func
    return decorator
