from netbox.api.viewsets import NetBoxModelViewSet

from ..filtersets import DomainFilterSet, RegistrarFilterSet
from ..models import Domain, Registrar
from .serializers import DomainSerializer, RegistrarSerializer


class RegistrarViewSet(NetBoxModelViewSet):
    queryset = Registrar.objects.all()
    serializer_class = RegistrarSerializer
    filterset_class = RegistrarFilterSet


class DomainViewSet(NetBoxModelViewSet):
    queryset = Domain.objects.all()
    serializer_class = DomainSerializer
    filterset_class = DomainFilterSet
