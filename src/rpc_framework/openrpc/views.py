import inspect
from typing import Any, Callable, Dict, List, Optional
import typing
from django.urls import reverse
from django.views import View
from django.shortcuts import render
from django.http.response import JsonResponse
from rpc_framework.openrpc.parser import SchemaParser
from rpc_framework.settings import settings
from rpc_framework.rpc import rpc
from rpc_framework.openrpc.types import Method, ContentDescriptor, Schema, OpenRPC, Info, Server

class OpenRPCSchemaView(View):
    rpc_endpoint_name: str = 'rpc'

    def get(self, request, *args, **kwargs):
        parser = SchemaParser(request)
        return JsonResponse(parser.schema.model_dump(exclude_none=True, by_alias=True))



class OpenRPCDocsView(View):

    template = 'openrpc/docs.html'
    title = settings.OPENRPC_TITLE

    openrpc_docs_js_url = settings.OPENRPC_DOCS_JS_URL
    openrpc_docs_css_url = settings.OPENRPC_DOCS_CSS_URL


    url_name: str = 'schema'
    url: Optional[str] = None


    def get(self, request, *args, **kwargs):

        context = {
            "title": self.title,
            "open_rpc_spec": self._get_schema_url(),
            "open_rpc_js": self.openrpc_docs_js_url,
            "open_rpc_css": self.openrpc_docs_css_url,
        }

        return render(request, self.template, context)
    

    def _get_schema_url(self):
        return self.url or reverse(self.url_name)