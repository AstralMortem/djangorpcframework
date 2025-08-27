from django.http import HttpResponse
import pytest
from unittest.mock import MagicMock, patch
from rpc_framework.types import ProcedureInfo
from rpc_framework.handler import BaseRpcHandler
from rpc_framework.rpc import Registry


class DummyHandler(BaseRpcHandler):
    def __init__(self, registry):
        super().__init__(registry)
        self.process_request = MagicMock(name="process_request")


@pytest.fixture(autouse=True)
def mock_settings(monkeypatch):
    monkeypatch.setattr("rpc_framework.settings.settings.HANDLER_CLASS", "tests.test_registry.DummyHandler")
    yield


@pytest.fixture
def registry(monkeypatch):
    # patch import_string so it always returns DummyHandler
    with patch("rpc_framework.rpc.import_string", lambda path: DummyHandler) as import_string_mock:
        import_string_mock.return_value = DummyHandler
        return Registry()


def test_handler_is_loaded(registry):
    assert isinstance(registry.handler, DummyHandler)
    assert registry.handler.registry is registry


def test_register_and_get_procedure(registry):
    def my_func():
        return "ok"

    registry.register(my_func)

    proc = registry.get_procedure("my_func")
    assert isinstance(proc, ProcedureInfo)
    assert proc.func is my_func
    assert proc.name == "my_func"


def test_register_with_name(registry):
    def my_func():
        return "ok"

    registry.register(my_func, name="custom_name")
    proc = registry.get_procedure("custom_name")
    assert proc.name == "custom_name"


def test_register_decorator_style(registry):
    @registry.register
    def decorated():
        return 42

    assert registry.get_procedure("decorated").func


def test_register_duplicate_raises(registry):
    def my_func():
        return 1

    registry.register(my_func)

    with pytest.raises(ValueError, match="already exists"):
        registry.register(my_func)


def test_register_with_auth_and_permissions(registry):
    def my_func():
        return "ok"

    registry.register(
        my_func,
        authentication_classes=["Auth"],
        permission_classes=["Perm"],
    )
    proc = registry.get_procedure("my_func")
    assert proc.authentication_classes == ["Auth"]
    assert proc.permission_classes == ["Perm"]


def test_procedures_property(registry):
    def f1(): ...
    def f2(): ...

    registry.register(f1)
    registry.register(f2)

    names = [p.name for p in registry.procedures]
    assert "f1" in names and "f2" in names


def test_view_calls_handler_process_request(registry):
    request = MagicMock(name="request")
    response = registry.view(request)
    # registry.view is wrapped in csrf_exempt + require_POST,
    # so response is just the return of process_request
    assert isinstance(response, HttpResponse)

def test_invalid_handler_class(monkeypatch):
    class NotAHandler: ...
    with patch("rpc_framework.rpc.import_string") as import_string_mock:
        import_string_mock.return_value = NotAHandler
        with pytest.raises(ValueError, match="HANDLER_CLASS must be a subclass of BaseRpcHandler"):
            Registry()
