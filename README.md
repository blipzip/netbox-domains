# NetBox Domains

A minimal [NetBox](https://github.com/netbox-community/netbox) plugin for tracking domain names.
Each domain has a name, a status (Active or Inactive), the registrar it is registered with, an
optional NetBox tenant, and NetBox contact assignments.

## Features

- Two object types, **Domains** and **Domain Registrars**, each with list, detail, add, edit and delete
  views, plus bulk import (CSV/YAML/JSON), bulk edit and bulk delete
- Every domain belongs to exactly one registrar. A registrar's page lists its domains, and a registrar
  can't be deleted while domains still use it.
- A Contacts tab on domains and registrars, using NetBox's own contacts and contact roles
- An optional tenant on each domain, as on core NetBox objects. A tenant's page counts its domains.
- Filtering domains by status, registrar, tenant, tenant group, tag, contact, contact role and contact group
- REST API at `/api/plugins/domains/domains/` and `/api/plugins/domains/registrars/`
- Domains and registrars appear in NetBox's global search
- A top-level **Domains** section in the navigation menu
- Tags, custom fields and the change log work as they do for core NetBox objects

## Compatibility

| NetBox Domains | NetBox        |
|----------------|---------------|
| 0.1.x          | 4.7.0 – 4.7.x |

See [COMPATIBILITY.md](COMPATIBILITY.md) for the full table. The plugin will not load on a NetBox
version outside this range.

## Installation

Install the package into NetBox's virtual environment:

```bash
source /opt/netbox/venv/bin/activate
pip install git+https://github.com/blipzip/netbox-domains
```

To keep the plugin installed across NetBox upgrades, add it to `local_requirements.txt` in the
NetBox root directory:

```bash
echo "netbox_domains @ git+https://github.com/blipzip/netbox-domains" >> /opt/netbox/local_requirements.txt
```

Enable the plugin in `configuration.py`:

```python
PLUGINS = ["netbox_domains"]
```

Apply the migrations and restart NetBox:

```bash
cd /opt/netbox/netbox
python3 manage.py migrate
sudo systemctl restart netbox netbox-rq
```

### netbox-docker

Follow the [netbox-docker plugin guide](https://github.com/netbox-community/netbox-docker/wiki/Using-Netbox-Plugins):

1. Add `netbox_domains @ git+https://github.com/blipzip/netbox-domains` to `plugin_requirements.txt`.
2. Add `"netbox_domains"` to `PLUGINS` in `configuration/plugins.py`.
3. Rebuild the image.

Migrations run automatically when the container starts.

## Configuration

The plugin has no settings.

## Usage

Both object types are in the **Domains** section of the navigation menu. Create at least one
registrar before adding domains. When you import domains, the `registrar` column takes the
registrar's name, for example:

```csv
name,status,registrar,tenant
example.com,active,Example Registrar,Example Tenant
```

The `tenant` column is optional and also takes a name.

Contacts and their roles are NetBox's own. Define roles under **Organization > Contact Roles**,
then assign contacts on a domain's **Contacts** tab. Each assignment needs a role.

Before a name is saved, it is lowercased and any trailing dot is removed. Names must have at least
two labels, such as `example.com`. Internationalised names must be entered as punycode
(`xn--...`). The plugin checks syntax only: it does not check TLDs against any registry.

## Development

The tests run inside a NetBox installation that has the plugin installed and enabled:

```bash
python3 manage.py test netbox_domains
```

CI runs ruff, a package build, and the test suite against NetBox 4.7 on every push to `main` and
every pull request into `main`. See [.github/workflows/ci.yml](.github/workflows/ci.yml).

## License

Apache License 2.0. See [LICENSE](LICENSE).

NetBox Domains is an independent community plugin. It is not affiliated with or endorsed by
NetBox Labs. NetBox is a trademark of NetBox Labs, Inc.
