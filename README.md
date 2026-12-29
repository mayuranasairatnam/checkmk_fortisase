# API-based Checkmk Plugin for FortiSASE

[<img src="docs/assets/octicons/download-16.svg" width="16" height="16" alt=""> Download MKP](https://github.com/mayuranasairatnam/checkmk_fortisase/releases/latest) · [<img src="docs/assets/octicons/book-16.svg" width="16" height="16" alt=""> Installation](#installation)

[<img src="docs/assets/octicons/bug-16.svg" width="16" height="16" alt=""> Report a Bug](https://github.com/mayuranasairatnam/checkmk_fortisase/issues/new?title=Bug%3A%20) · [<img src="docs/assets/octicons/light-bulb-16.svg" width="16" height="16" alt=""> Request a Feature](https://github.com/mayuranasairatnam/checkmk_fortisase/issues/new?title=Feature%3A%20) · [<img src="docs/assets/octicons/git-pull-request-16.svg" width="16" height="16" alt=""> Contribute](CONTRIBUTING.md)

---

Author: **Mayuran Asairatnam** · Package: **check_fortisase** · Version: **1.0.5**

Monitor FortiSASE with a native Checkmk special agent.
The agent runs on the Checkmk server and queries the FortiSASE API over HTTPS.

## Monitoring scope

| Service | Measurements and alert levels |
| --- | --- |
| FortiSASE Version | Release and platform from `data.buildInfo`, e.g. `Release: 26.4.1, Platform: 7.4`. UNKNOWN if either value is missing. |
| FortiSASE API | Successful resource queries, errors and collection duration; WARN for partial failure, CRIT for authentication or total collection failure |
| FortiSASE SWG &lt;location&gt; | Session count and received/sent session bytes |
| FortiSASE VPN &lt;location&gt; | Session count and received/sent session bytes |
| FortiSASE VPN/SWG Bandwidth &lt;location&gt; | Shared user-access and outbound receive/transmit rates |
| FortiSASE Private Access Bandwidth &lt;location&gt; | Private-access receive/transmit or unclassified throughput |
| FortiSASE Thin Edge Bandwidth &lt;region&gt; | Thin Edge receive/transmit or unclassified throughput |
| FortiSASE FortiExtender Bandwidth &lt;region&gt; | FortiExtender receive/transmit or unclassified throughput |
| FortiSASE FortiGate Bandwidth &lt;region&gt; | FortiGate receive/transmit or unclassified throughput |
| FortiSASE Certificate &lt;certificate&gt; | Remaining lifetime; default WARN below 30 days, CRIT below 14 days |
| FortiSASE License | FortiCare expiry date, licensed, used and free seats plus utilization, WARN from 90%, CRIT from 100% |
| FortiSASE Identity Providers | Provider inventory and identity validation |
| FortiSASE IDP &lt;provider&gt; | Domain/GUID, IDP and connector status, sync errors, devices, users, progress and sync age |
| FortiSASE Private Access &lt;hub&gt; &lt;PoP&gt; VPN Status | Configured hub tunnel status within the PoP |
| FortiSASE Private Access &lt;hub&gt; &lt;PoP&gt; Link Health | Link status and maximum latency, jitter and packet loss within the PoP |
| FortiSASE Private Access &lt;hub&gt; &lt;PoP&gt; BGP Status | Configured BGP neighbor state within the PoP |

Location names use `city (datacenter)` when the API provides both identifiers.
For example: `FortiSASE SWG Zurich (zrh-g2)`. The SSO certificate appears as
`FortiSASE Certificate (Microsoft Azure Federated SSO Certificate)` when that
certificate is returned.

InboundUser and Outbound rates are collected once per location in the VPN/SWG
bandwidth service. SWG and VPN services retain their own session measurements.
Only remote certificates are collected. Private-access services use hub aliases and PoP labels.
Link alert levels are configurable. Node summaries use city/datacenter labels
from the site configuration, with raw identities retained in details.
See the monitoring reference for node
grouping and the sequence-number mapping.

If the optional IDP endpoint returns `API response has an unexpected data structure`,
the collector skips IDP service discovery without triggering an API warning.
Authentication and permission errors remain visible.

See the [monitoring reference](docs/monitoring.md) for metrics, graphs and alert behavior.

## Authentication methods

Use a dedicated FortiCloud API user with a **Local** permission profile and **FortiSASE Read-only** access to the tenant. The agent obtains OAuth tokens using the API ID and password.

## Installation

1. Download and enable the MKP under **Setup → Maintenance → Extension packages**.
2. Create the monitoring host with **Configured API integrations, no Checkmk agent**.
3. In **Setup**, search for **FortiSASE**, create an integration rule and restrict it to the host.
4. Enter the required credentials and review the monitoring scope and connection settings.
5. Save the rule, activate changes, run service discovery and accept the services.

See [installation](docs/installation.md) for the exact fields and defaults,
[authentication](docs/authentication.md) for account permissions, and
[monitoring](docs/monitoring.md) for services and thresholds.

## Compatibility and validation

- **Checkmk:** 2.4 and 2.5
- **Requirements:** Python 3.11+ and `requests`.
- **Compatibility:** The FortiCloud API credentials must grant access to the selected monitoring endpoints.
- **Validation:** The plugin includes automated offline tests. The maintainer verified it in Checkmk using a real device or live service.

## Tested environments

| Component | Tested versions |
| --- | --- |
| FortiSASE | 26.3.2 (7.4), 26.4.1 (7.4) |
| Checkmk | 2.4, 2.5 |

## Documentation

| Guide | Contents |
| --- | --- |
| [Installation](docs/installation.md) | Host setup, settings and connection checks |
| [Authentication and API access](docs/authentication.md) | Local permission profile, API credentials and access errors |
| [Monitoring reference](docs/monitoring.md) | Services, metrics, units, thresholds and graphs |
| [Development](docs/development.md) | Layout, tests, builds, CI and release workflow |

## Contributing and license

This project is independently developed and maintained. It is not affiliated with, sponsored by, or endorsed by the vendors of the products it integrates with.

See the [Contributing Guidelines](CONTRIBUTING.md) and [Code of Conduct](CODE_OF_CONDUCT.md).

Licensed under [GPL-2.0-or-later](LICENSE). Copyright (C) 2026 Mayuran Asairatnam.
The MKP includes the license text. Device and service subscriptions are separate.
This software is provided without warranty.

[GitHub Octicons](https://github.com/primer/octicons) are licensed under [MIT](docs/assets/octicons/LICENSE).
