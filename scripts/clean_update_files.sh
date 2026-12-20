#!/usr/bin/env bash
# Removes the files left behind by update packages: apply_update_v*.sh, ai-document-analyst_v*.zip,
# .update_log and the .update_backup_* folders. Run it from the project folder after an update works.
set -e
cd "$(dirname "$0")/.."
ls -d apply_update_v*.sh ai-document-analyst_v*.zip .update_log .update_backup_* 2>/dev/null || { echo "Nothing to clean."; exit 0; }
read -r -p "Delete the files listed above? [y/N] " a
[ "$a" = "y" ] && rm -rf apply_update_v*.sh ai-document-analyst_v*.zip .update_log .update_backup_* && echo "Cleaned."
