# Minimal NetBox configuration for CI only; not shipped in the package.
ALLOWED_HOSTS = ['*']

DATABASES = {
    'default': {
        'ENGINE': 'django.db.backends.postgresql',
        'NAME': 'netbox',
        'USER': 'netbox',
        'PASSWORD': 'netbox',
        'HOST': 'localhost',
        'PORT': '',
    },
}

REDIS = {
    'tasks': {'HOST': 'localhost', 'PORT': 6379, 'DATABASE': 0},
    'caching': {'HOST': 'localhost', 'PORT': 6379, 'DATABASE': 1},
}

SECRET_KEY = 'ci-only-secret-key-ci-only-secret-key-ci-only-secret-key'

PLUGINS = ['netbox_domains']

LOGGING = {'version': 1, 'disable_existing_loggers': True}
