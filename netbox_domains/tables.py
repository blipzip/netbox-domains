import django_tables2 as tables
from django.utils.translation import gettext_lazy as _

from netbox.tables import NetBoxTable, OrganizationalModelTable, columns
from tenancy.tables import ContactsColumnMixin, TenancyColumnsMixin

from .models import Domain, Registrar


class RegistrarTable(ContactsColumnMixin, OrganizationalModelTable):
    name = tables.Column(verbose_name=_('Name'), linkify=True)
    domain_count = columns.LinkedCountColumn(
        viewname='plugins:netbox_domains:domain_list',
        url_params={'registrar_id': 'pk'},
        verbose_name=_('Domains'),
    )
    tags = columns.TagColumn(url_name='plugins:netbox_domains:registrar_list')

    class Meta(OrganizationalModelTable.Meta):
        model = Registrar
        fields = (
            'pk', 'id', 'name', 'domain_count', 'description', 'slug', 'comments', 'tags', 'contacts',
            'actions', 'created', 'last_updated',
        )
        default_columns = ('pk', 'name', 'domain_count', 'description')


class DomainTable(TenancyColumnsMixin, ContactsColumnMixin, NetBoxTable):
    name = tables.Column(linkify=True)
    status = columns.ChoiceFieldColumn()
    registrar = tables.Column(verbose_name=_('Registrar'), linkify=True)
    tags = columns.TagColumn(url_name='plugins:netbox_domains:domain_list')

    class Meta(NetBoxTable.Meta):
        model = Domain
        fields = (
            'pk', 'id', 'name', 'status', 'registrar', 'tenant', 'tenant_group', 'contacts', 'tags', 'created',
            'last_updated',
        )
        default_columns = ('pk', 'name', 'status', 'registrar', 'tenant', 'contacts')
