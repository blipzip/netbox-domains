from django.utils.translation import gettext_lazy as _

from netbox.plugins import PluginMenu, PluginMenuButton, PluginMenuItem


def _item(model, label):
    # A menu entry with the Add and Import buttons that core menu items have
    return PluginMenuItem(
        link=f'plugins:netbox_domains:{model}_list',
        link_text=label,
        permissions=[f'netbox_domains.view_{model}'],
        buttons=(
            PluginMenuButton(
                f'plugins:netbox_domains:{model}_add', _('Add'), 'mdi mdi-plus-thick',
                permissions=[f'netbox_domains.add_{model}'],
            ),
            PluginMenuButton(
                f'plugins:netbox_domains:{model}_bulk_import', _('Import'), 'mdi mdi-upload',
                permissions=[f'netbox_domains.add_{model}'],
            ),
        ),
    )


menu = PluginMenu(
    label=_('Domains'),
    groups=(
        (_('Domains'), (
            _item('domain', _('Domains')),
            _item('registrar', _('Domain Registrars')),
        )),
    ),
    icon_class='mdi mdi-web',
)
