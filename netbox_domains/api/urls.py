from netbox.api.routers import NetBoxRouter

from . import views

router = NetBoxRouter()
router.register('domains', views.DomainViewSet)
router.register('registrars', views.RegistrarViewSet)

urlpatterns = router.urls
