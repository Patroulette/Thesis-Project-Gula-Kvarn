from pathlib import Path
import matplotlib
matplotlib.use('Agg')
import pandas as pd
import matplotlib.pyplot as plt


data_path = Path(__file__).resolve().parent.parent / 'Testdata' / 'temperaturdata.csv'

# Read the semicolon-separated CSV with decimal commas.
df = pd.read_csv(data_path, sep=';', header=None, decimal=',', engine='python')

# Keep only the useful columns and rename them.
df = df[[0, 1, 2, 3, 4, 5, 6, 7]].copy()
df.columns = ['time', 'sensor1', 'sensor2', 'sensor3', 'sensor4', 'sensor5', 'sensor6', 'weather']

# Parse the datetime column and group by time of day.
df['time'] = pd.to_datetime(df['time'], format='%Y-%m-%d %H:%M')
df['hour'] = df['time'].dt.hour

sensor_cols = ['sensor1', 'sensor2', 'sensor3', 'sensor4', 'sensor5', 'sensor6', 'weather']
selected_hours = [1, 7, 13, 19]

# Create a separate subplot for each time of day.
fig, axes = plt.subplots(len(selected_hours), 1, figsize=(12, 4 * len(selected_hours)))
axes = axes if len(selected_hours) > 1 else [axes]

for ax, hour in zip(axes, selected_hours):
    subset = df[df['hour'] == hour].sort_values('time')
    if subset.empty:
        continue

    for col in sensor_cols:
        ax.plot(subset['time'], subset[col], marker='o', linewidth=1.2, label=col.replace('sensor', 'Sensor '))

    ax.set_title(f'Tidspunkt {hour:02d}:00')
    ax.set_ylabel('Temperatur')
    ax.tick_params(axis='x', rotation=45)
    ax.legend(loc='best', fontsize='small')

fig.suptitle('Temperaturdata uppdelad efter tid på dagen')
fig.tight_layout(rect=[0, 0, 1, 0.98])

output_path = Path(__file__).resolve().parent / 'temperaturplot_by_time.png'
fig.savefig(output_path, dpi=300, bbox_inches='tight')
print(f'Plot saved to {output_path}')

# Also save one separate figure per hour.
for hour in selected_hours:
    subset = df[df['hour'] == hour].sort_values('time')
    if subset.empty:
        continue

    single_fig, single_ax = plt.subplots(figsize=(12, 6))
    for col in sensor_cols:
        single_ax.plot(subset['time'], subset[col], marker='o', linewidth=1.2, label=col.replace('sensor', 'Sensor '))
    single_ax.set_title(f'Temperaturdata kl. {hour:02d}:00')
    single_ax.set_ylabel('Temperatur')
    single_ax.tick_params(axis='x', rotation=45)
    single_ax.legend(loc='best', fontsize='small')
    single_fig.tight_layout()
    single_fig.savefig(Path(__file__).resolve().parent / f'temperatur_{hour:02d}00.png', dpi=300, bbox_inches='tight')
    plt.close(single_fig)

plt.close(fig)