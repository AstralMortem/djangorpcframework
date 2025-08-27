import django

def pytest_configure(config):
    from django.conf import settings

    settings.configure(

        INSTALLED_APPS =(
            'django.contrib.admin',
            'django.contrib.auth',
            'django.contrib.contenttypes',
            'django.contrib.sessions',
            'django.contrib.sites',
            'django.contrib.staticfiles',
            'rpc_framework',
            'rpc_framework.openrpc',
        )

    )

    django.setup()