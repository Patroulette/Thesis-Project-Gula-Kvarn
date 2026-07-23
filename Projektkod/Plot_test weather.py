from pathlib import Path
import matplotlib
matplotlib.use('Agg')
import pandas as pd
import matplotlib.pyplot as plt

base_dir = Path(__file__).resolve().parent.parent
data_dir = base_dir / 'Testdata'
input_path = data_dir / 'kombinerad_vädertemperatur.csv'

fig, ax = plt.subplots(figsize=(12, 6))

series_map = [
    ('Kolmården-Strömstad', 3),
    ('Norrköping', 4),
    ('Oxelösund', 5),
]

df = pd.read_csv(
    input_path,
    sep=';',
    encoding='cp1252',
    engine='python',
    keep_default_na=False,
)
df['datetime'] = pd.to_datetime(
    df.iloc[:, 0].astype(str).str.strip() + ' ' + df.iloc[:, 1].astype(str).str.strip(),
    format='%Y-%m-%d %H:%M:%S',
    errors='coerce',
)

for label, column_index in series_map:
    values = pd.to_numeric(df.iloc[:, column_index].replace('#SAKNAS!', pd.NA), errors='coerce')
    plot_df = pd.DataFrame({'datetime': df['datetime'], 'value': values}).dropna(subset=['value']).sort_values('datetime')
    ax.plot(plot_df['datetime'], plot_df['value'], marker='o', linewidth=1.2, label=label)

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