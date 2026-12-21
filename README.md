# Sediment Sample Management

A lightweight GitHub Pages app for looking up a sediment sample's origin and
storage location by Sample ID or QR code.

## Inventory columns

The Excel master is stored outside the GitHub repository in the Rutgers
OneDrive-synced folder:

`C:\Users\alexr\Rutgers University\Rutgers Sediment Research Group - Sediment Sample Management\Sample List.xlsx`

It keeps these seven columns:

1. `Sample ID`
2. `Hyperlink` (clickable link to the sample record)
3. `QR Code`
4. `Sample Location` (where the sample came from)
5. `Storage Location` (where the sample is kept)
6. `Sample Date`
7. `Quantity`

The existing inventory's `Plant Location` values were carried into `Sample
Location`, and its `Location` values into `Storage Location`. No other sample
details are included.

The website reads `samples.csv`; it does not read Excel directly. The QR code
opens `viewer.html?id={SampleID}` and displays the matching location fields.

## Update sample data

1. Edit the Excel master in the Rutgers folder. Make sure OneDrive has finished
   syncing before continuing.
2. The local-only `local_sample_sync_config.json` points the updater at that
   workbook.
3. Run `UpdateSamplesNow.cmd` to export the workbook and publish an updated
   `samples.csv` to GitHub. The workbook itself stays outside the repository.
   To export without committing or pushing, run:

   ```powershell
   python tools\update_samples_from_local_excel.py --export-only
   ```

   The export-only option lets you review `samples.csv` before publishing it
   manually.

The exporter supports both the new `Sample Location` / `Storage Location`
headers and the original `Plant Location` / `Location` headers, as well as
mapping the original `Date Received` column to `Sample Date`. GitHub Pages
cannot access files on your computer directly; the local updater reads the
OneDrive-synced workbook and publishes only the generated CSV for the website.

## Deploy

The GitHub Actions workflow deploys the site to GitHub Pages when changes are
pushed to `main`. See [DEPLOYMENT.md](./DEPLOYMENT.md) for repository setup.

**Privacy:** GitHub Pages sites are public unless the repository and plan
support private Pages. Confirm that sample locations are appropriate to publish
before enabling deployment.
