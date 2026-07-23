from pathlib import Path
import matplotlib
matplotlib.use('Agg')
import pandas as pd
import matplotlib.pyplot as plt

base_dir = Path(__file__).resolve().parent.parent
xdata_dir = base_dir / 'Testdata'


def read_kombinerad_temperatur(path: Path):
    df = pd.read_csv(path, sep=';', encoding='cp1252', engine='python', keep_default_na=False)
    df = df.loc[:, ~df.columns.str.contains('^Unnamed')]
    if 'Datum' not in df.columns or 'Tid (UTC)' not in df.columns:
        return []
    df['datetime'] = pd.to_datetime(
        df['Datum'].astype(str).str.strip() + ' ' + df['Tid (UTC)'].astype(str).str.strip(),
        format='%Y-%m-%d %H:%M:%S',
        errors='coerce',
    )
    series = []
    for col in df.columns:
        if 'Lufttemperatur' in str(col):
            values = pd.to_numeric(df[col].replace('#SAKNAS!', pd.NA), errors='coerce')
            plot_df = pd.DataFrame({'datetime': df['datetime'], 'value': values}).dropna(subset=['value']).sort_values('datetime')
            if not plot_df.empty:
                label = str(col).replace('Lufttemperatur ', '').strip()
                series.append((f'Kombinerad {label}', plot_df))
    return series


def read_temperaturdata(path: Path):
    df = pd.read_csv(path, sep=';', header=None, decimal=',', engine='python', keep_default_na=False)
    df = df.dropna(axis=1, how='all')
    if df.shape[1] < 2:
        return []
    df.columns = ['time'] + [f'Sensor {i}' for i in range(1, df.shape[1])]
    df['datetime'] = pd.to_datetime(df['time'].astype(str).str.strip(), format='%Y-%m-%d %H:%M', errors='coerce')
    series = []
    for col in df.columns[1:]:
        values = pd.to_numeric(df[col].astype(str).str.replace(',', '.', regex=False), errors='coerce')
        plot_df = pd.DataFrame({'datetime': df['datetime'], 'value': values}).dropna(subset=['value']).sort_values('datetime')
        if not plot_df.empty:
            series.append((col, plot_df))
    return series


def read_location_file(path: Path, label: str):
    df = pd.read_csv(path, sep=';', header=None, engine='python', keep_default_na=False)
    if df.shape[1] < 3:
        return []
    df['datetime'] = pd.to_datetime(
        df[0].astype(str).str.strip() + ' ' + df[1].astype(str).str.strip(),
        format='%Y-%m-%d %H:%M:%S',
        errors='coerce',
    )
    values = pd.to_numeric(df[2].replace('#SAKNAS!', pd.NA), errors='coerce')
    plot_df = pd.DataFrame({'datetime': df['datetime'], 'value': values}).dropna(subset=['value']).sort_values('datetime')
    return [(label, plot_df)] if not plot_df.empty else []


series = []
series += read_kombinerad_temperatur(xdata_dir / 'kombinerad_vädertemperatur.csv')
series += read_temperaturdata(xdata_dir / 'temperaturdata.csv')
series += read_location_file(xdata_dir / 'ks_temperaturdata.csv', 'KS (separate file)')
series += read_location_file(xdata_dir / 'nor_temperaturdata.csv', 'Norrköping (separate file)')
series += read_location_file(xdata_dir / 'ox_temperaturdata.csv', 'Oxelösund (separate file)')

if not series:
    raise RuntimeError('No temperature series were found in Testdata.')

fig, ax = plt.subplots(figsize=(14, 8))
for label, plot_df in series:
    ax.plot(plot_df['datetime'], plot_df['value'], marker='o', linewidth=1.0, markersize=3, label=label)

ax.set_title('Alla temperaturserier från Testdata')
ax.set_xlabel('Tid')
ax.set_ylabel('Temperatur')
ax.grid(True, alpha=0.3)
ax.tick_params(axis='x', rotation=45)
ax.legend(loc='upper left', bbox_to_anchor=(1.02, 1), fontsize='small')
fig.tight_layout(rect=[0, 0, 0.78, 1])

output_path = Path(__file__).resolve().parent / 'all_temperature_data.png'
fig.savefig(output_path, dpi=300, bbox_inches='tight')
plt.close(fig)

print(f'Combined temperature plot saved to {output_path}')
