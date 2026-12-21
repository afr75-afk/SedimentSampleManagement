# Optional Power Automate Update

The included GitHub Actions workflow can accept a complete CSV string through a
`repository_dispatch` event named `update_samples_csv`, or through the workflow
dispatch form.

The CSV must use these headers, in this order:

```text
Sample ID,Hyperlink,QR Code,Sample Location,Storage Location,Sample Date,Quantity
```

When configuring Power Automate, create a CSV table from the Excel inventory
and send its complete output as `csv_content`. The GitHub connection must have
write access to the target repository. Configure the flow to dispatch to
`afr75-afk/SedimentSampleManagement`.

If Power Automate regenerates the data, have it include the new viewer URL in
`Hyperlink`. The local exporter also creates the URL from each Sample ID.
