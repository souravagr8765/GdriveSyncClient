# Changelog

All notable changes to this project will be documented in this file.

## [1.0.0] - 2026-02-08

### Added
- Initial release of `GdriveSyncClient`.
- Support for `safe-one-way` (copy), `mirror-one-way` (sync), and `two-way` (bisync) modes.
- Automatic recovery for `bisync` errors using `--resync`.
- YAML-based configuration.
- file-based logging in `logs/` directory.
