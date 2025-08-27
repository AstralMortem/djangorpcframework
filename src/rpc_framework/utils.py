from typing import List, Optional, Sequence, Type
from django.utils.module_loading import import_string




def import_class_list(classes: Sequence[str], *, compare_subclass: Optional[Type] = None) -> List[Type]:
    c_list = []
    for c in classes:
        if compare_subclass is not None and not issubclass(c, compare_subclass):
            raise ValueError(f"{c} is not a subclass of {compare_subclass}")
        c_list.append(import_string(c))
    return c_list
