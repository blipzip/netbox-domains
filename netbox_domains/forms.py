from django import forms
from django.utils.translation import gettext_lazy as _

from netbox.forms import (
    NetBoxModelBulkEditForm, NetBoxModelFilterSetForm, NetBoxModelForm, NetBoxModelImportForm,
    OrganizationalModelBulkEditForm, OrganizationalModelFilterSetForm, OrganizationalModelForm,
    OrganizationalModelImportForm,
)
from tenancy.forms import ContactModelFilterForm, TenancyFilterForm, TenancyForm
from tenancy.models import Tenant
from utilities.forms import add_blank_choice
from utilities.forms.fields import (
    CSVChoiceField, CSVModelChoiceField, DynamicModelChoiceField, DynamicModelMultipleChoiceField, SlugField,
    TagFilterField,
)
from utilities.forms.rendering import FieldSet

from .choices import DomainStatusChoices
from .models import Domain, Registrar

#
# Registrars
#


class RegistrarForm(OrganizationalModelForm):
    slug = SlugField()

    fieldsets = (FieldSet('name', 'slug', 'description', 'tags', name=_('Domain Registrar')),)

    class Meta:
        model = Registrar
        fields = ('name', 'slug', 'description', 'owner', 'comments', 'tags')


class RegistrarFilterForm(ContactModelFilterForm, OrganizationalModelFilterSetForm):
    model = Registrar
    fieldsets = (
        FieldSet('q', 'filter_id', 'tag'),
        FieldSet('owner_group_id', 'owner_id', name=_('Ownership')),
        FieldSet('contact', 'contact_role', 'contact_group', name=_('Contacts')),
    )
    tag = TagFilterField(model)


class RegistrarBulkEditForm(OrganizationalModelBulkEditForm):
    model = Registrar
    fieldsets = (FieldSet('description'),)
    nullable_fields = ('description', 'comments')


class RegistrarImportForm(OrganizationalModelImportForm):

    class Meta:
        model = Registrar
        fields = ('name', 'slug', 'description', 'owner', 'comments', 'tags')


#
# Domains
#


class DomainForm(TenancyForm, NetBoxModelForm):
    registrar = DynamicModelChoiceField(
        label=_('Registrar'),
        queryset=Registrar.objects.all(),
        quick_add=True,
    )

    fieldsets = (
        FieldSet('name', 'status', 'registrar', 'tags', name=_('Domain')),
        FieldSet('tenant_group', 'tenant', name=_('Tenancy')),
    )

    class Meta:
        model = Domain
        fields = ('name', 'status', 'registrar', 'tenant_group', 'tenant', 'tags')


class DomainFilterForm(TenancyFilterForm, ContactModelFilterForm, NetBoxModelFilterSetForm):
    model = Domain
    fieldsets = (
        FieldSet('q', 'filter_id', 'tag'),
        FieldSet('status', 'registrar_id', name=_('Domain')),
        FieldSet('tenant_group_id', 'tenant_id', name=_('Tenancy')),
        FieldSet('contact', 'contact_role', 'contact_group', name=_('Contacts')),
    )
    status = forms.MultipleChoiceField(label=_('Status'), choices=DomainStatusChoices, required=False)
    registrar_id = DynamicModelMultipleChoiceField(
        label=_('Registrar'),
        queryset=Registrar.objects.all(),
        required=False,
    )
    tag = TagFilterField(model)


class DomainBulkEditForm(NetBoxModelBulkEditForm):
    status = forms.ChoiceField(
        label=_('Status'), choices=add_blank_choice(DomainStatusChoices), required=False,
    )
    registrar = DynamicModelChoiceField(
        label=_('Registrar'),
        queryset=Registrar.objects.all(),
        required=False,
    )
    tenant = DynamicModelChoiceField(
        label=_('Tenant'),
        queryset=Tenant.objects.all(),
        required=False,
    )

    model = Domain
    fieldsets = (FieldSet('status', 'registrar', 'tenant'),)
    nullable_fields = ('tenant',)


class DomainImportForm(NetBoxModelImportForm):
    status = CSVChoiceField(label=_('Status'), choices=DomainStatusChoices)
    registrar = CSVModelChoiceField(
        label=_('Registrar'),
        queryset=Registrar.objects.all(),
        to_field_name='name',
        help_text=_('Name of the registrar the domain is registered with'),
    )
    tenant = CSVModelChoiceField(
        label=_('Tenant'),
        queryset=Tenant.objects.all(),
        to_field_name='name',
        required=False,
        help_text=_('Name of the assigned tenant'),
    )

    class Meta:
        model = Domain
        fields = ('name', 'status', 'registrar', 'tenant', 'tags')
