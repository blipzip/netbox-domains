from django.utils.translation import gettext_lazy as _

from utilities.choices import ChoiceSet


class DomainStatusChoices(ChoiceSet):
    key = 'Domain.status'

    ACTIVE = 'active'
    INACTIVE = 'inactive'

    CHOICES = [
        (ACTIVE, _('Active'), 'green'),
        (INACTIVE, _('Inactive'), 'gray'),
    ]
