from pathlib import Path
import matplotlib
matplotlib.use('Agg')
import pandas as pd
import matplotlib.pyplot as plt

base_dir = Path(__file__).resolve().parent.parent
data_dir = base_dir / 'Testdata'

files = {
    'Oxelösund': data_dir / 'ox_temperaturdata.csv',
    'Kolmården-Strömstad': data_dir / 'ks_temperaturdata.csv',
    'Norrköping': data_dir / 'nor_temperaturdata.csv',
}

fig, ax = plt.subplots(figsize=(12, 6))

for label, path in files.items():
    df = pd.read_csv(
        path,
        sep=';',
        header=None,
        usecols=[0, 1, 2],
        names=['date', 'time', 'value'],
        engine='python',
        keep_default_na=False,
    )
    df['value'] = pd.to_numeric(df['value'], errors='coerce')
    df['datetime'] = pd.to_datetime(df['date'] + ' ' + df['time'], format='%Y-%m-%d %H:%M:%S')
    df = df.dropna(subset=['value']).sort_values('datetime')

    ax.plot(df['datetime'], df['value'], marker='o', linewidth=1.2, label=label)

ax.set_title('Temperatur jämfört mellan platser')
ax.set_xlabel('Tid')
ax.set_ylabel('Temperatur')
ax.grid(True, alpha=0.3)
ax.tick_params(axis='x', rotation=45)
ax.legend()

fig.tight_layout()
output_path = Path(__file__).resolve().parent / 'temperature_comparison.png'
fig.savefig(output_path, dpi=300, bbox_inches='tight')
plt.close(fig)

print(f'Plot saved to {output_path}')