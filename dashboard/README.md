# Macao Tourism Recovery dashboard

Run the dashboard from the project folder containing the notebook, using a Python environment with the dashboard dependencies:

```powershell
python -m pip install -r dashboard/requirements.txt
python dashboard/app.py
```

Open [the dashboard](http://127.0.0.1:8050) in a browser. Keep the terminal open while presenting and press Ctrl+C to stop the server.

- **RQ1** switches the baseline for the annual recovery index. The waterfall uses the fixed 2025 versus 2019 endpoint.
- **RQ2** switches the visitor type in the monthly-share comparison.
- **RQ3** switches the study period for the scatter plot and correlation summaries.

The app reads the notebook’s prepared CSVs from the project’s `data/` and `tables/` folders. Keep those folders next to the notebook and the `dashboard/` folder when sharing the package.
