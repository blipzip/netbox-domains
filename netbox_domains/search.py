from netbox.search import SearchIndex

from .models import Domain, Registrar


class DomainIndex(SearchIndex):
    model = Domain
    fields = (('name', 100),)
    display_attrs = ('status', 'registrar', 'tenant')


class RegistrarIndex(SearchIndex):
    model = Registrar
    fields = (
        ('name', 100),
        ('slug', 110),
        ('description', 500),
        ('comments', 5000),
    )
    display_attrs = ('description',)


indexes = [DomainIndex, RegistrarIndex]
