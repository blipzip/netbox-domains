import re

from django.core.exceptions import ValidationError
from django.utils.translation import gettext_lazy as _

# Syntax only: two or more labels, the last alphabetic or punycode. No TLD list.
DOMAIN_NAME = re.compile(
    r'(?=.{1,253}\Z)'
    r'(?:[a-z0-9](?:[a-z0-9-]{0,61}[a-z0-9])?\.)+'
    r'(?:[a-z]{2,63}|xn--[a-z0-9-]{0,58}[a-z0-9])'
)


def normalize_domain_name(value):
    return value.strip().lower().removesuffix('.')


def validate_domain_name(value):
    if not DOMAIN_NAME.fullmatch(value):
        raise ValidationError(_('Enter a valid domain name, such as example.com.'))
