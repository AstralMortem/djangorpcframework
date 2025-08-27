from typing import Optional
from django.urls import reverse
from django.views import View
from django.shortcuts import render
from django.http.response import JsonResponse
from rpc_framework.settings import settings


class OpenRPCSchemaView(View):

    def get(self, request, *args, **kwargs):
        return JsonResponse(self._build_schema())


    def _build_schema(self):
        return {
            "openrpc": "1.2.4",
            "info": {
                "title": "",
                "version": "1.0.0"
            },
            "methods": []
            }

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