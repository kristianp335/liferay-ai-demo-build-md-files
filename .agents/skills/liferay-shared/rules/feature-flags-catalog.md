# Feature Flags Catalog

> **Procedure:** `liferay-admin/references/FEATURE_FLAGS_GUIDE.md` owns the per environment mechanism and the restart.

Liferay feature flags that gate APIs and behavior the skills depend on. The full registry lives in `portal-impl/src/portal.properties` of the portal source; this is the working set.

Defaults change between quarterly releases. Reverify against the running portal at Control Panel → Instance Settings → Feature Flags.

## Critical Flags for Site, Object, and MCP Workflows

| Key | Default | Status | Unlocks | Needed For | Dependent On |
| --- | --- | --- | --- | --- | --- |
| `LPD-63311` | off | beta | MCP server (`/o/mcp` on 2026.Q1+, `/o/mcp/sse` on 2025.Q4) | `liferay-mcp`, site initializer builds | none |
| `LPD-62272` | off | release | AI Hub connection (Cell), `<ai-hub-agent>` Kaleo node (DXP 2026.Q3+) | `liferay-ai-hub` | none |
| `LPD-35443` | off | beta | Headless Admin Site public layout REST API | page APIs, site initializer builds | none |
| `LPD-38869` | on | deprecation | Private layout REST access | page APIs (private pages) | none |
| `LPD-39244` | off | beta | Headless Admin Fragment / page composition REST API | page and fragment APIs | none |
| `LPD-74328` | off | beta | Page element / page-specification creation and update (headless-admin-site) | page APIs, site initializer builds | `LPD-35443` |
| `LPD-17564` | off | release | Object collaborators API (per entry permissions) | object permissions | none |
| `LPD-52006` | off | beta | Object entry folders (nested folder structure) | objects | `LPD-17564` |
| `LPS-135430` | off | beta | External/custom object `storageType` (e.g. `function#<cet-key>`, `salesforce`); without it, creating the object fails with `400 ObjectDefinitionStorageTypeException` | Proxy objects (`objectEntryManager`) | none |
| `LPS-164563` | off | — | Data Set admin API (`/o/data-set-admin/...`); note the `LPS` prefix | Data Sets | none |
| `LPD-32867` | off | beta | Content provider integration for dynamic content sets (headless-delivery) | (informational) | none |
| `LPD-36010` | on | deprecation | Legacy object behavior toggle | (informational) | none |

**Status:** `beta` = experimental and may move; `release` = stable behind the flag for a transition period; `deprecation` = the previous default behavior is being phased out.

## Enabling a Flag

Write one line per flag to the active environment's `portal-ext.properties`:

```properties
feature.flag.LPD-XXXXX=true
```

A Tomcat restart is required for most flags to take effect.

## Verifying State

Three sources, in trust order:

1. Runtime configuration at Control Panel → Instance Settings → Feature Flags (Beta or Release tab).

1. `bundles/osgi/configs/com.liferay.portal.feature.flag*.config` for runtime overrides.

1. `<active-env>/portal-ext.properties` for declared overrides.

A flag missing from both files takes the portal default declared by `feature.flag.<KEY>` in the running JVM (built from `portal-impl/src/portal.properties` and downstream property files).

## References

- Configuring feature flags: `https://learn.liferay.com/w/dxp/security-and-administration/administration/configuring-liferay/feature-flags`
- Quarterly default changes:
	- `https://learn.liferay.com/w/dxp/self-hosted-installation-and-upgrades/upgrading-liferay/deprecations-and-breaking-changes-reference/2025-deprecations-and-breaking-changes/2025-q4-default-setting-and-feature-flag-changes`
	- `https://learn.liferay.com/w/dxp/self-hosted-installation-and-upgrades/upgrading-liferay/deprecations-and-breaking-changes-reference/2025-deprecations-and-breaking-changes/2025-q3-default-setting-and-feature-flag-changes`