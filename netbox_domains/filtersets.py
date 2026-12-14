import django_filters
from django.utils.translation import gettext_lazy as _

from netbox.filtersets import NetBoxModelFilterSet, OrganizationalModelFilterSet
from tenancy.filtersets import ContactModelFilterSet, TenancyFilterSet
from utilities.filtersets import register_filterset

from .choices import DomainStatusChoices
from .models import Domain, Registrar


@register_filterset
class RegistrarFilterSet(OrganizationalModelFilterSet, ContactModelFilterSet):

    class Meta:
        model = Registrar
        fields = ('id', 'name', 'slug', 'description')


@register_filterset
class DomainFilterSet(TenancyFilterSet, ContactModelFilterSet, NetBoxModelFilterSet):
    status = django_filters.MultipleChoiceFilter(choices=DomainStatusChoices)
    registrar_id = django_filters.ModelMultipleChoiceFilter(
        queryset=Registrar.objects.all(),
        distinct=False,
        label=_('Registrar (ID)'),
    )
    registrar = django_filters.ModelMultipleChoiceFilter(
        field_name='registrar__slug',
        queryset=Registrar.objects.all(),
        distinct=False,
        to_field_name='slug',
        label=_('Registrar (slug)'),
    )

    class Meta:
        model = Domain
        fields = ('id', 'name')

    def search(self, queryset, name, value):
        if not value.strip():
            return queryset
        return queryset.filter(name__icontains=value.strip())
