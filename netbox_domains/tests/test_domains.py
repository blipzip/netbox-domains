from django.core.exceptions import ValidationError
from django.db.models import ProtectedError
from django.test import TestCase
from django.urls import reverse

from tenancy.models import Contact, ContactAssignment, ContactRole, Tenant
from users.models import User

from ..models import Domain, Registrar

API = '/api/plugins/domains/domains/'
REGISTRAR_API = '/api/plugins/domains/registrars/'


class DomainNameTest(TestCase):
    @classmethod
    def setUpTestData(cls):
        cls.registrar = Registrar.objects.create(name='Registrar A', slug='registrar-a')

    def test_accepts_and_normalises(self):
        for given, stored in (
            ('Example.COM.', 'example.com'),
            (' a.co.uk ', 'a.co.uk'),
            ('xn--bcher-kva.example', 'xn--bcher-kva.example'),
            ('foo.xn--p1ai', 'foo.xn--p1ai'),
        ):
            with self.subTest(given):
                domain = Domain(name=given, registrar=self.registrar)
                domain.full_clean()
                self.assertEqual(domain.name, stored)

    def test_rejects(self):
        for name in (
            '', 'localhost', '10.0.0.1', '-a.com', 'a-.com', 'a..com', 'a_b.com', 'bücher.de',
            'example.com..', f'{"a" * 64}.com', f'{"a." * 126}com',
        ):
            with self.subTest(name), self.assertRaises(ValidationError):
                Domain(name=name, registrar=self.registrar).full_clean()


class RegistrarTest(TestCase):
    def test_domain_requires_registrar(self):
        with self.assertRaises(ValidationError) as cm:
            Domain(name='example.com').full_clean()
        self.assertIn('registrar', cm.exception.message_dict)

    def test_invalid_name_and_missing_registrar_reported_together(self):
        with self.assertRaises(ValidationError) as cm:
            Domain(name='not_a_domain').full_clean()
        self.assertIn('name', cm.exception.message_dict)
        self.assertIn('registrar', cm.exception.message_dict)

    def test_registrar_with_domains_cannot_be_deleted(self):
        registrar = Registrar.objects.create(name='Registrar A', slug='registrar-a')
        Domain.objects.create(name='example.com', registrar=registrar)
        with self.assertRaises(ProtectedError):
            registrar.delete()


class DomainViewTest(TestCase):
    @classmethod
    def setUpTestData(cls):
        cls.user = User.objects.create_user(username='test', is_superuser=True)
        cls.registrar = Registrar.objects.create(name='Registrar A', slug='registrar-a')
        cls.other_registrar = Registrar.objects.create(name='Registrar B', slug='registrar-b')
        cls.tenant = Tenant.objects.create(name='Tenant A', slug='tenant-a')

    def setUp(self):
        self.client.force_login(self.user)

    def post_api(self, data):
        return self.client.post(API, data, content_type='application/json')

    def test_form_normalises_name(self):
        add = reverse('plugins:netbox_domains:domain_add')
        response = self.client.post(add, {'name': 'Example.com.', 'status': 'active', 'registrar': self.registrar.pk})
        self.assertEqual(response.status_code, 302)
        self.assertEqual(Domain.objects.get().name, 'example.com')

    def test_api_normalises_name_and_sets_defaults(self):
        response = self.post_api({'name': 'Example.NET.', 'registrar': self.registrar.pk})
        self.assertEqual(response.status_code, 201, response.content)
        self.assertEqual(response.json()['name'], 'example.net')
        self.assertEqual(response.json()['status']['value'], 'active')
        self.assertEqual(response.json()['registrar']['id'], self.registrar.pk)
        self.assertIsNone(response.json()['tenant'])

    def test_api_refuses_duplicate_after_normalising(self):
        Domain.objects.create(name='example.com', registrar=self.registrar)
        response = self.post_api({'name': 'EXAMPLE.COM.', 'registrar': self.registrar.pk})
        self.assertEqual(response.status_code, 400, response.content)
        self.assertIn('name', response.json())

    def test_api_requires_registrar(self):
        response = self.post_api({'name': 'example.org'})
        self.assertEqual(response.status_code, 400, response.content)
        self.assertIn('registrar', response.json())

    def test_api_sets_tenant(self):
        response = self.post_api({'name': 'example.info', 'registrar': self.registrar.pk, 'tenant': self.tenant.pk})
        self.assertEqual(response.status_code, 201, response.content)
        self.assertEqual(response.json()['tenant']['id'], self.tenant.pk)

    def test_clone_copies_status_registrar_and_tenant(self):
        domain = Domain.objects.create(
            name='example.com', status='inactive', registrar=self.other_registrar, tenant=self.tenant,
        )
        attrs = domain.clone()
        self.assertEqual(attrs['status'], 'inactive')
        self.assertEqual(attrs['registrar'], self.other_registrar.pk)
        self.assertEqual(attrs['tenant'], self.tenant.pk)
        self.assertNotIn('name', attrs)

    def test_csv_import_by_registrar_name(self):
        response = self.client.post(reverse('plugins:netbox_domains:domain_bulk_import'), {
            'data': (
                'name,status,registrar,tenant\n'
                'example.com,active,Registrar B,Tenant A\n'
                'example.org,active,Registrar B,\n'
            ),
            'format': 'csv',
            'csv_delimiter': ',',
        })
        self.assertEqual(response.status_code, 302, response.content)
        self.assertEqual(
            [(d.name, d.registrar, d.tenant) for d in Domain.objects.all()],
            [('example.com', self.other_registrar, self.tenant), ('example.org', self.other_registrar, None)],
        )

    def test_pages_and_filters(self):
        domain = Domain.objects.create(name='example.com', registrar=self.registrar, tenant=self.tenant)
        Domain.objects.create(name='example.org', status='inactive', registrar=self.other_registrar)
        role = ContactRole.objects.create(name='Owner', slug='owner')
        contact = Contact.objects.create(name='Test Contact')
        ContactAssignment.objects.create(object=domain, contact=contact, role=role)

        for url in (
            reverse('plugins:netbox_domains:domain_list'),
            domain.get_absolute_url(),
            reverse('plugins:netbox_domains:domain_contacts', args=[domain.pk]),
            reverse('plugins:netbox_domains:domain_changelog', args=[domain.pk]),
            reverse('plugins:netbox_domains:domain_edit', args=[domain.pk]),
            reverse('plugins:netbox_domains:domain_delete', args=[domain.pk]),
            reverse('plugins:netbox_domains:domain_bulk_import'),
            reverse('plugins:netbox_domains:registrar_list'),
            self.registrar.get_absolute_url(),
            reverse('plugins:netbox_domains:registrar_contacts', args=[self.registrar.pk]),
            reverse('plugins:netbox_domains:registrar_edit', args=[self.registrar.pk]),
            reverse('plugins:netbox_domains:registrar_bulk_import'),
            reverse('plugins:netbox_domains:registrar_add'),
            reverse('plugins:netbox_domains:domain_add') + f'?registrar={self.registrar.pk}',
            '/',
            self.tenant.get_absolute_url(),
        ):
            with self.subTest(url):
                self.assertEqual(self.client.get(url).status_code, 200)

        # The tenant's Related Objects panel counts its domains
        response = self.client.get(self.tenant.get_absolute_url())
        self.assertContains(response, f'/plugins/domains/domains/?tenant_id={self.tenant.pk}')

        for query, expected in (
            (f'contact={contact.pk}', ['example.com']),
            (f'contact_role={role.pk}', ['example.com']),
            ('status=inactive', ['example.org']),
            ('q=.org', ['example.org']),
            (f'registrar_id={self.registrar.pk}', ['example.com']),
            ('registrar=registrar-b', ['example.org']),
            (f'tenant_id={self.tenant.pk}', ['example.com']),
            ('tenant=tenant-a', ['example.com']),
            ('tenant_id=null', ['example.org']),
        ):
            with self.subTest(query):
                results = self.client.get(f'{API}?{query}').json()['results']
                self.assertEqual([r['name'] for r in results], expected)

        registrars = self.client.get(f'{REGISTRAR_API}?q=registrar-a').json()['results']
        self.assertEqual([(r['name'], r['domain_count']) for r in registrars], [('Registrar A', 1)])
