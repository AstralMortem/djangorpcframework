import json
from typing import Any, Dict, List, Optional, Sequence, TYPE_CHECKING, Type
from django.utils.module_loading import import_string

if TYPE_CHECKING:
    from rpc_framework.types import RpcRequestType

def strip_none(obj: Any) -> Any:
    """Recursively drop keys with value None (useful for optional JSON fields)."""
    if isinstance(obj, dict):
        return {k: strip_none(v) for k, v in obj.items() if v is not None}
    if isinstance(obj, list):
        return [strip_none(v) for v in obj]
    return obj

def make_batch(items: Sequence["RpcRequestType"]) -> List[Dict[str, Any]]:
    return [i.to_dict() for i in items]

def batch_to_json(items: Sequence["RpcRequestType"], *, indent: Optional[int] = None) -> str:
    return json.dumps([strip_none(i.to_dict()) for i in items],
                      separators=None if indent else (",", ":"), indent=indent)


def import_class_list(classes: Sequence[str], *, compare_subclass: Optional[Type] = None) -> List[Type]:
    c_list = []
    for c in classes:
        if compare_subclass is not None and not issubclass(c, compare_subclass):
            raise ValueError(f"{c} is not a subclass of {compare_subclass}")
        c_list.append(import_string(c))
    return c_list
