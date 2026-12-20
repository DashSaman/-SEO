# Didehban / GrowthOS 2026.12.20.4

A local Windows application with a loopback dashboard, public-site monitoring, editorial queue, aggregate sales ledger and offline campaign drafts. This clean package omits historical private analytics, customer data, bindings and credentials. Python 3.12 plus requests and lxml are prerequisites. See Desk/requirements.txt.

From the extracted package run: powershell.exe -NoProfile -ExecutionPolicy RemoteSigned -File .\\Install.ps1 -Destination "C:\\Didban-2026.12.20.4"

The installer verifies SHA-256 files, copies to a fresh directory, and runs an isolated health check. Use -Enable only for a new installation with no other owner of the named scheduled tasks. Verify, Backup and Uninstall actions validate installation ownership. Uninstall disables owned tasks and preserves all data. Install updates into a new versioned directory, verify, then migrate private data in a maintenance window. Update.ps1 installs a separate version and optionally imports schema-checked paused daily, local and queue snapshots from a private archive. Synthetic migration passed. Keep the aggregate financial ledger separately. Full clean-VM and reboot tests remain pending. Only explicitly authorized social bindings may publish.

The Marketing integration is a manual versioned aggregate interchange and local preview. The external connector is unverified. No paid API is required by the core. Commercial redistribution terms need owner approval. Preserve third-party license notices.
