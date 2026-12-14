# NetBox Domains

NetBox plugin (Django app `netbox_domains`) for domain names, their registrars, tenants and contacts.
It targets NetBox 4.7 (`min_version`/`max_version` in `netbox_domains/__init__.py`).

- Repository: https://github.com/blipzip/netbox-domains
- PyPI project: `netbox_domains` (owner BlipZip), published from GitHub Actions. See [Releasing](#releasing).
- Display name: **NetBox Domains**

## Naming and trademark

- In prose, write "NetBox", with N and B capitalised. NetBox's style guide forbids "Netbox" and any
  other variant. Use lowercase `netbox` only in code, package names and paths.
- NetBox Labs publishes no rule for or against third-party plugins using "NetBox" in their names
  (checked 2026-12-14). Its plugin docs, the plugin catalog, the netbox repo README and NOTICE, and the
  Legal and Policy Center say nothing about it, and there is no trademark policy page. Most community
  plugins in the catalog use a `netbox-`/`netbox_` prefix, for example netbox-routing and netbox-wdm.
- NetBox Labs' website Terms of Use (clauses 7.1 and 7.7) forbid using NetBox's name, trademarks or
  logo without written consent. The terms cover the website, but treat the brand with the same care:
  - Never use NetBox or NetBox Labs logos or artwork.
  - Never claim or imply that the plugin is official, certified, partnered or endorsed. "Certified",
    "Official", "Partner" and "Compatible" are badges in NetBox Labs' catalog. Use them only if NetBox
    Labs grants them.
  - Keep the disclaimer at the end of README.md, which says the plugin is not affiliated with NetBox
    Labs and that NetBox is a trademark of NetBox Labs, Inc.
  - Use the NetBox name only to describe what the plugin works with ("a plugin for NetBox").

## NetBox plugin rules

NetBox's plugin docs (`docs/plugins/index.md`, "Limitations") say a plugin may not:

- alter, remove or override core models. Adding a foreign key from a plugin model to a core model,
  such as `Domain.tenant`, is fine.
- register URLs outside `/plugins` (UI) and `/api/plugins` (API). This plugin's `base_url` is `domains`.
- override core templates. Use template extensions to add content to core pages.
- change core settings, or disable or hide core components.

Conventions this repo follows:

- **Plugin config:** `netbox_domains/__init__.py` exposes `config = DomainsConfig`, with `name`,
  `verbose_name`, `version`, `author`, `author_email`, `base_url`, `min_version` and `max_version`.
- **Version:** single-sourced from `__version__`. pyproject reads it with
  `[tool.setuptools.dynamic]`.
- **Version bumps:** a version is final once its GitHub release (`v<version>`) exists. Every PR that
  changes `main` after that must bump `__version__` in the same PR, following semver: patch for fixes and
  changes outside the plugin (CI, docs, packaging), minor for new features or a new NetBox series, major
  for breaking changes. Before 1.0, breaking changes bump the minor version. With the bump, add a new
  "unreleased" section at the top of `CHANGELOG.md` and a row to `COMPATIBILITY.md`. Never edit the
  CHANGELOG section of a released version.
- **Dependencies:** never add NetBox to `dependencies`. The plugin installs into NetBox's own
  environment.
- **NetBox version range:**
  - Keep `max_version` at the newest tested NetBox series, for example `4.7.99`.
  - Update `COMPATIBILITY.md` (newest release first) and the table in the README together.
  - Supporting a new NetBox series means CI runs green against it first: add it to the `test` matrix
    in `.github/workflows/ci.yml`.
- **Base classes:** use NetBox's, matching the core model each plugin model resembles.
  - Registrar follows dcim's Manufacturer: `OrganizationalModel` plus the `OrganizationalModel*`
    form, filterset, table and serializer classes.
  - Domain follows Circuit for tenancy: `TenancyForm`, `TenancyFilterSet`, `TenancyColumnsMixin`
    and `TenancyFilterForm`.
- **Reverse names on core models:** namespace any `related_name` on a core model so it can't clash
  with other plugins, as with `Tenant.netbox_domains`.
- **Views:** register them with `@register_model_view` and use `generic/object.html` with the
  `netbox.ui` layout and panels. There are no plugin templates.
- **Translation:** wrap user-facing strings in `gettext_lazy`.
- **Migrations:**
  - Generate them with `makemigrations`, which needs `DEVELOPER=true`.
  - Never edit a migration once it has been published.
  - CI fails if a model change has no migration.

## Code style

- ruff with line length 120 and rules E, F and W. Migrations are excluded.
- Imports follow NetBox's grouping: stdlib and third party (including Django), then NetBox apps,
  then local. This is why ruff's isort rule (`I`) is off.

## Commands

The plugin needs a NetBox install to run. Locally that is `../netbox-docker`, whose `docker-compose.override.yml`
builds the plugin from this folder. To test the working copy without rebuilding, mount it and put it
first on `PYTHONPATH`:

```bash
cd ../netbox-docker && docker compose run --rm -T -v "$PWD/../netbox-domains:/plugin" -e PYTHONPATH=/plugin netbox \
  sh -c 'cd /opt/netbox/netbox && /opt/netbox/venv/bin/python manage.py test netbox_domains --keepdb --noinput'
```

The first run without `--keepdb` builds the test database from scratch, which takes about 10 minutes.

- Check for missing migrations: `manage.py makemigrations netbox_domains --check --dry-run`
- Lint: `ruff check .`
- Build: `python -m build && twine check --strict dist/*`

Record user-visible changes in `CHANGELOG.md`.

## Releasing

`.github/workflows/publish.yml` publishes to PyPI with trusted publishing (OIDC). No PyPI token is stored
anywhere: never add one as a secret.

- **Trigger:** publishing a GitHub release. Its tag must be `v` plus `__version__`, for example `v0.1.0`,
  or the build job fails before anything is uploaded. PyPI never accepts the same version twice.
- **Jobs:** `build` builds and checks the distributions without special permissions and uploads them as an
  artifact. `publish` runs in the `Release` environment, the only job with `id-token: write`, and uploads
  them with `pypa/gh-action-pypi-publish`.
- **Release environment:** the GitHub environment that gates publishing. Only `v*` tags may deploy to it, a
  maintainer must approve each deployment, and it has no secrets. Don't use it in any other job or workflow.
- **PyPI trusted publisher:** owner `blipzip`, repository `netbox-domains`, workflow `publish.yml`,
  environment `Release`. Renaming the workflow file or the environment breaks publishing until the
  publisher on PyPI is updated to match.
- **Pinning:** actions in `publish.yml` are pinned to commit SHAs with a version comment, and pip tools to
  exact versions. Keep them pinned when updating.

To release: `__version__` was already bumped by the first PR after the previous release (see Version
bumps). In a PR, change that version's `CHANGELOG.md` heading from "unreleased" to the release date and
merge it to `main`. Then publish a GitHub release from `main` tagged `v<__version__>` and approve the
deployment.
