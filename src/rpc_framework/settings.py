from django.conf import settings as dj_settings

_DEFAULTS = {
    'HANDLER_CLASS': 'rpc_framework.handler.JsonRpcHandler',
    'DEFAULT_ENCODING': 'utf-8',
    'POPULATE_MODULES': [],
    'DEFAULT_AUTHENTICATION_CLASSES': [],
    'DEFAULT_PERMISSION_CLASSES': [],

    'OPENRPC_TITLE': 'OpenRPC Docs',
    'OPENRPC_DOCS_CSS_URL': 'https://unpkg.com/openrpc-docs@latest/dist/openrpc-docs.css',
    'OPENRPC_DOCS_JS_URL': 'https://unpkg.com/openrpc-docs@latest/dist/openrpc-docs.umd.js'

}

class _SettingsProxy:
    def __getattr__(self, name):
        if hasattr(dj_settings, 'RPC_FRAMEWORK') and name in dj_settings.RPC_FRAMEWORK:
            return dj_settings.RPC_FRAMEWORK[name]
        return _DEFAULTS[name]
    
settings = _SettingsProxy()