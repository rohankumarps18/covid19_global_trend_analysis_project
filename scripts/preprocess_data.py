import pandas as pd
import os


def transform_data(file_path, value_name):
    # 1) Read raw CSV
    df = pd.read_csv(file_path)

    # 2) Identify the “date” columns (they look like M/D/YY)
    date_cols = df.columns[df.columns.str.match(r'\d{1,2}/\d{1,2}/\d{2}$')]

    # 3) Group by country and sum only the date columns
    grouped = df.groupby('Country/Region')[date_cols].sum()

    # 4) Transpose so that dates become the index
    ts = grouped.T

    # 5) Convert index to real datetimes
    ts.index = pd.to_datetime(ts.index, format='%m/%d/%y')

    # 6) Melt into long form
    result = (
        ts
        .reset_index()
        .melt(id_vars='index', var_name='Country', value_name=value_name)
        .rename(columns={'index': 'Date'})
    )
    return result


# ———————————
# Paths
base_dir = os.path.abspath(os.path.join(os.path.dirname(__file__), '..'))
raw_dir = os.path.join(base_dir, 'data', 'raw')
processed_dir = os.path.join(base_dir, 'data', 'processed')

# ———————————
# Process each series
confirmed = transform_data(
    os.path.join(raw_dir, "time_series_covid19_confirmed_global.csv"),
    "Confirmed"
)
deaths = transform_data(
    os.path.join(raw_dir, "time_series_covid19_deaths_global.csv"),
    "Deaths"
)
recovered = transform_data(
    os.path.join(raw_dir, "time_series_covid19_recovered_global.csv"),
    "Recovered"
)

# ———————————
# Merge into one DataFrame
df = confirmed.merge(deaths, on=['Date', 'Country']).merge(recovered, on=['Date', 'Country'])

# ———————————
# Save clean CSV
os.makedirs(processed_dir, exist_ok=True)
out_path = os.path.join(processed_dir, 'covid_global_cleaned.csv')
df.to_csv(out_path, index=False)

print(f"✅ Cleaned data written to: {out_path}")
