# Development, tests and releases

[← README](../README.md) · [Installation](installation.md) · [Authentication](authentication.md) · [Monitoring](monitoring.md)

## Source layout, tests and reproducible package build

Sources live under `cmk_addons_plugins/fortisase/`. The local import symlink
`cmk_addons/plugins` points to `../cmk_addons_plugins` and is excluded from the
package.

| File | Purpose |
| --- | --- |
| `libexec/agent_fortisase` | FortiCloud OAuth, API collection and agent section output |
| `server_side_calls/fortisase.py` | Builds the special-agent command with a password-store reference |
| `rulesets/special_agent.py` | Credentials, request timeout and TLS verification in Setup |
| `rulesets/check_parameters.py` | Certificate, private-access and identity-provider alert settings |
| `graphing/fortisase.py` | Metric definitions and graphs |
| `agent_based/fortisase_api.py` | API collection status |
| `agent_based/fortisase_swg.py` / `fortisase_vpn.py` | Regional session counts and byte totals |
| `agent_based/fortisase_pop.py` | Shared user-access and outbound bandwidth |
| `agent_based/fortisase_bandwidth.py` | Private-access, Thin Edge, FortiExtender and FortiGate bandwidth |
| `agent_based/fortisase_certificates.py` | Remote certificate expiry |
| `agent_based/fortisase_license.py` | License seat allocation and utilization |
| `agent_based/fortisase_private_access.py` | Hub VPN, BGP and link health |
| `agent_based/fortisase_idp.py` | Identity-provider inventory and synchronization health |
| `lib/common.py` | Shared validation, models, location formatting and session evaluation |
| `tests/` | Offline transport, check, release and packaging tests |
| `build_mkp.py` | Reproducible native MKP build |
| `.github/` | CI checks and automatic releases |

Run these commands from the project root using Python 3.12 to match CI.
Create a virtual environment once and activate it in each new shell.

```sh
python3 -m venv .venv
. .venv/bin/activate
python3 -m pip install 'requests>=2.31,<3'
python3 -B -m unittest discover -s tests -v
python3 -B build_mkp.py
```

Tests use mocked HTTP responses and small Checkmk API doubles when Checkmk is
unavailable. They cover OAuth grants/cache/401 retry, secret transport, partial
failures, traffic aggregation and zero values, session joins, certificate expiry,
registration relationships, duplicate/anonymous identities, missing counters,
malformed final samples, aggregate overflow, check-time certificate lifetime,
version selection, license seat allocation and deterministic packaging. No
credentials or network calls are needed. All monitoring features, including
private-access hubs and identity providers, have also been live-tested by the maintainer against a FortiSASE tenant in
Checkmk, including service discovery. Offline tests do not establish real Checkmk
loader/form compatibility or tenant behavior. When validating changes, test
installation, forms, activation, discovery and service output in a real site,
including an empty tenant and a failed endpoint.

The package test compares the built MKP with `tests/expected_package.json`.
When adding, renaming or removing packaged files, review the file list and
update the expected paths and executable in the same change.

To check reproducibility, compare the default build above with a second build
using the same sources and Python environment. A silent `cmp` with exit code 0
means the files are identical.

```sh
first=$(mktemp) &&
  cp check_fortisase-1.0.5.mkp "$first" &&
  python3 -B build_mkp.py &&
  cmp "$first" check_fortisase-1.0.5.mkp &&
  rm "$first"
```

## Check the installed package

As the Checkmk site user, replace `HOST` with the configured host name.
Use `cmk -D HOST` to check the data source and `cmk -d HOST` to inspect the agent output.
After service discovery, run `cmk -nv HOST` and compare the results with the
[monitoring guide](monitoring.md). Keep the agent output private.

## CI and releases

`.github/workflows/ci.yml` runs on pull requests and pushes to `main`.
Changes limited to Markdown files (`**/*.md`) and documentation paths
(`**/docs/**`) skip the workflow. CI runs lint checks and offline tests,
builds the MKP and uploads it as an artifact.

Only a successful push build on `main` triggers publication of the versioned
MKP as a GitHub Release asset. `.github/scripts/release_version.py` reuses
the highest stable `vMAJOR.MINOR.PATCH` tag on the current commit.
Otherwise it increments the highest stable tag's patch number or starts at
`v1.0.0` if no stable tags exist.

`build_mkp.py` creates `check_fortisase-1.0.5.mkp` by default. It accepts
`--version MAJOR.MINOR.PATCH`. Metadata targets Checkmk 2.4.0 through 2.5.99;
this defines the supported Checkmk version range.
The archive contains `info`, `info.json` and `cmk_addons_plugins.tar`. File
ordering, timestamps, ownership and compression metadata are deterministic;
libexec members are executable. Generated MKPs and Python caches are ignored.

## Lint checks

Run the workflow commands from the project root with the virtual environment
active. Ruff checks Python files and the extensionless script pattern shown
below. yamllint checks YAML files.

```sh
python3 -m pip install ruff==0.17.4 yamllint==1.38.0
python3 -m ruff check --isolated --target-version py311 --select E4,E7,E9,F --config 'extend-include = ["**/libexec/agent_*"]' .
yamllint -d '{extends: default, ignore: [".git/", ".venv/", ".ansible/", "dist/"]}' .
```
