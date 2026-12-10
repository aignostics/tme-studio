## v0.5.0 (2026-12-10)

### BREAKING CHANGE

- requires OpenTME v2.0 and its updated settings files.
FeatureColumnSelector and its subclasses are replaced by FeatureSelector,
utils.to_allcaps and utils.get_features_file_for_indication are removed,
and TIPClassifier reads the curated TIL columns. ([45ea4c8](https://github.com/aignostics/tme-studio/commit/45ea4c880de1e469b7c5adbf73e1297332d73829))

### Feat

- support OpenTME v2.0 (#178) ([45ea4c8](https://github.com/aignostics/tme-studio/commit/45ea4c880de1e469b7c5adbf73e1297332d73829))

## v0.4.0 (2026-08-05)

### Fix

- **ci**: add --keyring-provider disabled to uv publish (#116) ([e763dfa](https://github.com/aignostics/tme-studio/commit/e763dfa72c10a104a557691156e74aae1999523f))
- **ci**: invoke cz via uv run in bump workflow (#115) ([e5bec9b](https://github.com/aignostics/tme-studio/commit/e5bec9be0d0c3a94612894eb10ae1d95e46b6f50))
- **release**: clear stuck 0.4.0 bump remnants, harden bump, merge renovate (#114) ([264068c](https://github.com/aignostics/tme-studio/commit/264068cb8200ea1189877500533ed83ffc2ad615))

## v0.3.0 (2026-06-18)

### Feat

- Update column names to open-tme v1.1 (#85) ([8148f71](https://github.com/aignostics/tme-studio/commit/8148f719ffcf6a118ed39b8ebf14fef719091a10))

### Fix

- **audit**: ignore CVE-2026-3219 in pip with no available fix ([58c27a8](https://github.com/aignostics/tme-studio/commit/58c27a8efaf3be388619125130aa6d1dd1336684))
- Refine README links and formatting (#32) ([53b2e6c](https://github.com/aignostics/tme-studio/commit/53b2e6cd616f3bd6f6ce7887f3a39bd596625cbd))
