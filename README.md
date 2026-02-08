# GdriveSyncClient

A systematic, automated Python script to manage Rclone sync tasks with robust logging and error handling.

## Features

- **Multiple Sync Modes**:
    - **Safe One-Way** (`safe-one-way`): Uses `rclone copy`. Adds new files to destination, never deletes.
    - **Mirror One-Way** (`mirror-one-way`): Uses `rclone sync`. Makes destination identical to source (deletes files on destination).
    - **Two-Way** (`two-way`): Uses `rclone bisync`. synchronizes changes in both directions.
- **Robust Logging**: Detailed logs stored in `logs/` directory for audit trails.
- **Configurable**: Define tasks easily in `config/config.yaml`.
- **Error Recovery**: Automatically attempts to recover from `bisync` failures by running with `--resync`.

## Prerequisites

1.  **Python 3.8+**
2.  **Rclone**: Must be installed and available in your system PATH (`rclone version` should work).
3.  **Dependencies**:
    ```bash
    pip install -r requirements.txt
    ```

## Configuration

Edit `config/config.yaml` to define your sync tasks:

```yaml
settings:
  log_level: INFO
  dry_run: false  # Set to true to test without making changes

tasks:
  - name: "Document Backup"
    mode: "safe-one-way"
    source: "~/Documents"
    destination: "gdrive:Backups/Documents"
```

## Usage

Run the script from the project root:

```bash
python src/rclone_sync.py
```

## Logs

Logs are stored in the `logs/` directory.
- `operation.log`: Contains detailed execution logs.

## Troubleshooting

- **Bisync Errors**: If a two-way sync fails due to database corruption or first-run issues, the script will attempt to run with `--resync` automatically once.
