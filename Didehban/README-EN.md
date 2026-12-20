# Didehban / GrowthOS 2026.12.20.5

A local Windows application with a loopback dashboard, public-site monitoring, editorial queue, aggregate sales ledger and offline campaign drafts. This clean package omits historical private analytics, customer data, bindings and credentials. The offline x64 Windows package includes verified Python 3.13.17, requests, lxml and their dependencies. Python on PATH and network access are unnecessary for core installation. Voice recognition still requires optional dependencies and a local model. Sample projects are initially inactive.

From the extracted package run: powershell.exe -NoProfile -ExecutionPolicy RemoteSigned -File .\\Install.ps1 -Destination "C:\\Didban-2026.12.20.5"

The installer verifies SHA-256 files, copies to a fresh directory, and runs an isolated health check. Use -Enable only for a new installation with no other owner of the named scheduled tasks. Verify, Backup and Uninstall actions validate installation ownership. Uninstall disables owned tasks and preserves all data. Install updates into a new versioned directory, verify, then migrate private data in a maintenance window. Update.ps1 installs a separate version and optionally imports schema-checked paused daily, local, execution queue and Growth30 financial ledger snapshots from a private archive. Synthetic migration passed. Active leases are cleared or paused during private transfer. Full clean-VM and reboot tests remain pending. Only explicitly authorized social bindings may publish.

The Marketing integration is a manual versioned aggregate interchange and local preview. The external connector is unverified. No paid API is required by the core. Commercial redistribution terms need owner approval. Preserve third-party license notices.

Run the separate Bootstrap.ps1 with -Archive, -Sha256 from SHA256SUMS and -Destination for a hash-verified, one-command offline installation. The existing supervisor also runs bounded cached-evidence reviews; retries and tenant-scoped receipts are durable. No automatic external write is enabled.

## Optional QA and reproducible source build

Use the bundled Runtime/python.exe Tools/IndexGapCheck.py with --input, --site and --output for offline staged HTML only. Tools/Accessibility.py uses an existing authorized Playwright Python environment and Chrome. To build the offline archive from the public source checkout: python -B Build-Offline.py --cache ./build-cache --output ./Didehban.zip. Dependencies are downloaded from pinned publisher URLs and verified against the release manifest.
