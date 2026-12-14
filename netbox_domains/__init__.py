from netbox.plugins import PluginConfig

__version__ = '0.1.1'


class DomainsConfig(PluginConfig):
    name = 'netbox_domains'
    verbose_name = 'NetBox Domains'
    description = 'Domain names, their registrars, tenants and contacts'
    version = __version__
    author = 'BlipZip'
    author_email = 'inbox@blip.zip'
    base_url = 'domains'
    min_version = '4.7.0'
    max_version = '4.7.99'


config = DomainsConfig
