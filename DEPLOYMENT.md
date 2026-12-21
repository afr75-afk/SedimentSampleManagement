# GitHub Pages Deployment

The `.github/workflows/pages.yml` workflow deploys this static site whenever
changes are pushed to `main`.

## Initial setup

1. Create a GitHub repository named `SedimentSampleManagement` in the
   `afr75-afk` account and push this project to its `main` branch.
2. In the repository settings, enable GitHub Pages with **GitHub Actions** as
   the build and deployment source.
3. Wait for the Pages workflow to complete. The site URL is:

   `https://afr75-afk.github.io/SedimentSampleManagement/`

Sample links and QR codes use:

`https://afr75-afk.github.io/SedimentSampleManagement/viewer.html?id={SampleID}`

## Privacy

GitHub Pages is publicly accessible unless the repository and GitHub plan
support private Pages. Verify that sample IDs and storage locations may be
published before pushing the inventory or enabling the workflow. The Excel
master is kept in the local Rutgers OneDrive folder, is ignored by Git, and is
not included in the Pages artifact. The local updater publishes only the
viewer files and generated `samples.csv`.

The QR formula in Excel uses Microsoft's `IMAGE` / `ENCODEURL` functions and
QuickChart to render a QR image from the `Hyperlink`. The `Hyperlink` remains a
clickable link if Excel image formulas are unavailable.
