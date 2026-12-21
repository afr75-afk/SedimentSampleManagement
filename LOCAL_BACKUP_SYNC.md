# Local Excel Export

The Excel master is stored in the OneDrive-synced Rutgers folder, outside the
Git repository. GitHub Pages cannot read files directly from your computer;
this local updater reads the workbook and publishes the generated CSV.

## Setup

1. Install Python and the Excel reader:

   ```powershell
   python -m pip install openpyxl
   ```

2. Copy `local_sample_sync_config.example.json` to
   `local_sample_sync_config.json` if the config is not already present.
3. Set `workbook_path` to the local OneDrive-synced Excel workbook.

## Export

Run `UpdateSamplesNow.cmd` after OneDrive has finished syncing. It exports the
workbook, commits the changed `samples.csv`, and pushes it to `main`. Git must
be authenticated and the repository must already have an initial commit.

To export without committing or pushing:

```powershell
python tools\update_samples_from_local_excel.py --export-only
```

The exporter writes only Sample ID, Hyperlink, QR Code, Sample Location,
Storage Location, Sample Date, and Quantity to `samples.csv`. The workbook is
excluded from Git; only the CSV is published to the site.
