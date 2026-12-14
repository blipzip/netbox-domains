from django.urls import include, path

from utilities.urls import get_model_urls

from . import views  # noqa: F401  (registers the model views)

urlpatterns = (
    path('domains/', include(get_model_urls('netbox_domains', 'domain', detail=False))),
    path('domains/<int:pk>/', include(get_model_urls('netbox_domains', 'domain'))),
    path('registrars/', include(get_model_urls('netbox_domains', 'registrar', detail=False))),
    path('registrars/<int:pk>/', include(get_model_urls('netbox_domains', 'registrar'))),
)
