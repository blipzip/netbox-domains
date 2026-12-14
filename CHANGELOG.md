# Changelog

All notable changes to this project are documented here. The project uses
[semantic versioning](https://semver.org/).

## 0.1.1 (unreleased)

The first release on PyPI.

- The plugin's name in NetBox, which is the group heading on the permissions pages, is now "Domains"
  instead of "NetBox Domains".
- Releases are published to PyPI from GitHub Actions when a GitHub release is published, using
  trusted publishing (OIDC), so no API token is stored.

## 0.1.0 (2026-12-14)

The first release. It supports NetBox 4.7.

- Domain model with a name and a status (Active or Inactive). Names are normalised (lowercased,
  trailing dot removed) and validated before they are saved.
- Domain Registrar model (name, slug, description, comments, owner). Every domain must be assigned to
  exactly one registrar, and a registrar can't be deleted while domains still use it.
- NetBox contact assignments on domains and registrars, shown on a Contacts tab.
- Optional NetBox tenant on domains, with tenant and tenant group filters and columns.
- UI views for list, detail, add, edit and delete, plus bulk import, bulk edit and bulk delete.
  Cloning a domain copies its status, registrar and tenant.
- REST API at `/api/plugins/domains/domains/` and `/api/plugins/domains/registrars/`, with
  filtering of domains by status, registrar, tenant, tag and contact.
- Domains and registrars in the global search.
- A top-level Domains section in the navigation menu.
- A publish workflow that runs when a GitHub release is published. It builds the package and is set
  up for PyPI trusted publishing (OIDC), so no API token is stored. Its upload step is turned off
  until the PyPI project exists.
