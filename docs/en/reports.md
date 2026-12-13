# Report library

[Português do Brasil](../pt-BR/reports.md) · [Collection](scan.md) · [Assessment](assess.md)

Save a report with menu option 5 or `nmlb scan`. Use menu option 6 to reopen it. Existing manually declared reports remain readable for compatibility; new manual registration is no longer supported.

## Find and import reports

On Linux, the default for `scan` is **Documents/NMLB/reports**. NMLB reads the quoted XDG_DOCUMENTS_DIR entry in user-dirs.dirs under XDG_CONFIG_HOME or ~/.config, accepting absolute paths and $HOME/ paths without running shell code. Without a configuration file it looks for an existing Documents or Documentos folder. An unavailable or unsafe documents directory falls back to **~/NMLB/reports**. Saving without `-o` prints the exact library folder (shown relative to `~` where possible) and the file name, so the destination is the same one reopened by **6**.

Only saving creates the NMLB subdirectories, with mode 0700 or stricter. An unsafe existing library is rejected. Default filenames use UTC and a numeric suffix on collision. Nicknames stay inside JSON. Explicit `-o` destinations follow the usual safety checks. Only request `--force` when deliberately replacing a valid machine report at an explicit path.

Choose **6** to see the library folder and the valid reports in it. Each entry shows the nickname separately from the manufacturer and model (for example `Lab PC - Lenovo ThinkPad T480`), a readable UTC date (`YYYY-MM-DD HH:MM UTC`) and the origin. Files that cannot be read or validated are skipped and counted, and only the valid entries are numbered. When the library is empty, the browser says so, shows the folder and explains that you can save a report first or import a file. Enter or `/q` returns to the menu. Press **I** to open an external file by path; import reads and validates the file without copying it, an invalid or missing path warns and asks again in the browser instead of leaving it, Enter at the path prompt goes back to the report prompt, and `/q` there leaves the browser. A report that changes after listing is reported as invalid and the list is rebuilt with fresh numbering. To keep an imported report in the library, copy the reviewed JSON file into the library folder yourself. Opening it with I does not add a permanent entry. Transfer files yourself after checking their contents. NMLB does not request permissions or transfer files automatically.

```sh
nmlb scan --label Lab -o machine.json
nmlb assess machine.json --verbose
nmlb assess machine.json --format json
```

## Detailed inventory snapshot

New `nmlb scan` reports and menu option 5 capture the same bounded, privacy-filtered component inventory as option 2 at save time. Option 6 opens the saved inventory by category, including the complete view. No live hardware collection is performed when opening a report. Measurements such as free space, temperatures and battery charge describe the time of capture, not the current state. The optional `inventory_snapshot` extension (version 1) stores display rows in the language selected when saving; the structured MachineReport 0.1 facts remain the assessment input. Older reports remain readable with their original limited summary; older NMLB installations may reject new reports. Private IP collection is explicitly disabled for saving, raw tool output is never persisted, and suspicious or oversized rows are omitted and counted. Review reports before sharing. Existing reports cannot recover observations that were never saved.
