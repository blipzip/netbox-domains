from django.core.exceptions import ValidationError
from django.db import models
from django.utils.translation import gettext_lazy as _

from netbox.models import NetBoxModel, OrganizationalModel
from netbox.models.features import ContactsMixin

from .choices import DomainStatusChoices
from .validators import normalize_domain_name, validate_domain_name


class Registrar(ContactsMixin, OrganizationalModel):
    """
    A company with which domain names are registered, such as Gandi or Namecheap.
    """
    class Meta:
        ordering = ('name',)
        verbose_name = _('domain registrar')
        verbose_name_plural = _('domain registrars')


class Domain(ContactsMixin, NetBoxModel):
    """
    A registered domain name, such as example.com.
    """
    name = models.CharField(verbose_name=_('name'), max_length=253, unique=True)
    status = models.CharField(
        verbose_name=_('status'),
        max_length=20,
        choices=DomainStatusChoices,
        default=DomainStatusChoices.ACTIVE,
    )
    registrar = models.ForeignKey(
        to=Registrar,
        on_delete=models.PROTECT,
        related_name='domains',
        verbose_name=_('registrar'),
    )
    tenant = models.ForeignKey(
        to='tenancy.Tenant',
        on_delete=models.PROTECT,
        # Namespaced, so it can't clash with another plugin's relation on Tenant
        related_name='netbox_domains',
        blank=True,
        null=True,
        verbose_name=_('tenant'),
    )

    clone_fields = ('status', 'registrar', 'tenant')

    class Meta:
        ordering = ('name',)
        verbose_name = _('domain')
        verbose_name_plural = _('domains')

    def __str__(self):
        return self.name

    def get_status_color(self):
        return DomainStatusChoices.colors.get(self.status)

    # Normalise here rather than in a field validator: forms and the API would run a
    # field validator on the raw input and reject "Example.com."
    def clean_fields(self, exclude=None):
        self.name = normalize_domain_name(self.name)
        errors = {}
        try:
            super().clean_fields(exclude=exclude)
        except ValidationError as e:
            errors = e.update_error_dict(errors)
        # Skip the syntax check if the name already failed (for example, it is blank)
        if 'name' not in errors and (not exclude or 'name' not in exclude):
            try:
                validate_domain_name(self.name)
            except ValidationError as e:
                errors['name'] = e.messages
        if errors:
            raise ValidationError(errors)

    def save(self, *args, **kwargs):
        self.name = normalize_domain_name(self.name)
        super().save(*args, **kwargs)
