import os
import sys
import yaml
import logging
import subprocess
import shutil
from datetime import datetime

# Setup paths
BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
CONFIG_PATH = os.path.join(BASE_DIR, "config", "config.yaml")
LOG_DIR = os.path.join(BASE_DIR, "logs")
LOG_FILE = os.path.join(LOG_DIR, "operation.log")

# Ensure log directory exists
os.makedirs(LOG_DIR, exist_ok=True)

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(message)s",
    handlers=[
        logging.FileHandler(LOG_FILE),
        logging.StreamHandler(sys.stdout)
    ]
)
logger = logging.getLogger(__name__)

def load_config():
    if not os.path.exists(CONFIG_PATH):
        logger.error(f"Config file not found at {CONFIG_PATH}")
        sys.exit(1)
    
    with open(CONFIG_PATH, "r") as f:
        try:
            return yaml.safe_load(f)
        except yaml.YAMLError as e:
            logger.error(f"Error parsing config file: {e}")
            sys.exit(1)

def check_rclone():
    if shutil.which("rclone") is None:
        logger.error("rclone executable not found in PATH.")
        sys.exit(1)

def run_rclone_command(command, dry_run=False):
    if dry_run:
        command.append("--dry-run")
    
    cmd_str = " ".join(command)
    logger.info(f"Executing: {cmd_str}")

    try:
        # Stream output in real-time
        process = subprocess.Popen(
            command,
            stdout=subprocess.PIPE,
            stderr=subprocess.STDOUT,
            text=True,
            encoding='utf-8',
            errors='replace' # Handle encoding errors gracefully
        )
        
        for line in process.stdout:
            print(line.strip()) # Print to console for user visibility
            # Optionally log verbose output only to file if needed, but for now we print
        
        process.wait()
        
        if process.returncode != 0:
            logger.error(f"Command failed with exit code {process.returncode}")
            return False, process.returncode
            
        return True, 0

    except Exception as e:
        logger.error(f"Failed to execute rclone: {e}")
        return False, -1

def main():
    logger.info("Starting Rclone Sync Script")
    check_rclone()
    config = load_config()
    
    settings = config.get("settings", {})
    dry_run = settings.get("dry_run", False)
    
    tasks = config.get("tasks", [])
    if not tasks:
        logger.warning("No tasks defined in config.yaml")
        return

    success_count = 0
    failure_count = 0

    for task in tasks:
        name = task.get("name", "Unnamed Task")
        mode = task.get("mode", "safe-one-way")
        source = os.path.expanduser(task.get("source", ""))
        destination = task.get("destination", "")

        logger.info(f"--- Starting Task: {name} ({mode}) ---")
        
        if not source or not destination:
            logger.error(f"Task '{name}' missing source or destination. Skipping.")
            failure_count += 1
            continue

        base_cmd = ["rclone", "--progress"]
        
        # Determine command based on mode
        if mode == "safe-one-way":
            cmd = base_cmd + ["copy", source, destination]
        elif mode == "mirror-one-way":
            cmd = base_cmd + ["sync", source, destination]
        elif mode == "two-way":
            cmd = base_cmd + ["bisync", source, destination]
        else:
            logger.error(f"Unknown mode '{mode}' for task '{name}'. Skipping.")
            failure_count += 1
            continue

        # Execute
        success, return_code = run_rclone_command(cmd, dry_run)

        # Handle Bisync Resync Recovery
        if not success and mode == "two-way":
            # Check for common bisync init errors (often exit code 1 or specific messages)
            # Rclone bisync generally asks for --resync if it's new or desynced
            logger.warning(f"Bisync task '{name}' failed. Attempting recovery with --resync...")
            
            resync_cmd = cmd + ["--resync"]
            success, return_code = run_rclone_command(resync_cmd, dry_run)
            
            if success:
                logger.info(f"Recovery successful for task '{name}'")
            else:
                logger.error(f"Recovery failed for task '{name}'")

        if success:
            logger.info(f"Task '{name}' completed successfully.")
            success_count += 1
        else:
            logger.error(f"Task '{name}' failed.")
            failure_count += 1

    logger.info("--- Sync Summary ---")
    logger.info(f"Total Tasks: {len(tasks)}")
    logger.info(f"Success: {success_count}")
    logger.info(f"Failed: {failure_count}")

if __name__ == "__main__":
    main()
