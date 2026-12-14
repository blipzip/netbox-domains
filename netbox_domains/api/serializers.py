from rest_framework import serializers
from rest_framework.validators import UniqueValidator

from netbox.api.fields import ChoiceField, RelatedObjectCountField
from netbox.api.serializers import NetBoxModelSerializer, OrganizationalModelSerializer
from tenancy.api.serializers import TenantSerializer

from ..choices import DomainStatusChoices
from ..models import Domain, Registrar
from ..validators import normalize_domain_name


class RegistrarSerializer(OrganizationalModelSerializer):
    domain_count = RelatedObjectCountField('domains')

    class Meta:
        model = Registrar
        fields = (
            'id', 'url', 'display_url', 'display', 'name', 'slug', 'description', 'owner', 'comments', 'tags',
            'custom_fields', 'created', 'last_updated', 'domain_count',
        )
        brief_fields = ('id', 'url', 'display', 'name', 'slug', 'description')


class DomainNameField(serializers.CharField):
    # Normalise before the uniqueness check, which is the only one the API makes
    def to_internal_value(self, data):
        return normalize_domain_name(super().to_internal_value(data))


class DomainSerializer(NetBoxModelSerializer):
    name = DomainNameField(max_length=253, validators=[UniqueValidator(queryset=Domain.objects.all())])
    status = ChoiceField(choices=DomainStatusChoices, required=False)
    registrar = RegistrarSerializer(nested=True)
    tenant = TenantSerializer(nested=True, required=False, allow_null=True)

    class Meta:
        model = Domain
        fields = (
            'id', 'url', 'display_url', 'display', 'name', 'status', 'registrar', 'tenant', 'tags', 'custom_fields',
            'created', 'last_updated',
        )
        brief_fields = ('id', 'url', 'display', 'name')
