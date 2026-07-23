from pathlib import Path
import numpy as np
import pandas as pd
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt

base_dir = Path(__file__).resolve().parent.parent
xdata_dir = base_dir / 'Testdata'

# Approximate relative coordinates for the stations used in the example.
# These are intentionally simple so the IDW map can be visualised directly.
stations = {
    'KS': (0.0, 0.0),
    'Norrköping': (140.0, 12.0),
    'Oxelösund': (180.0, 22.0),
}


def read_location_series(path: Path, label: str):
    df = pd.read_csv(
        path,
        sep=';',
        header=None,
        usecols=[0, 1, 2],
        names=['date', 'time', 'value'],
        engine='python',
        keep_default_na=False,
    )
    df['datetime'] = pd.to_datetime(
        df['date'].astype(str).str.strip() + ' ' + df['time'].astype(str).str.strip(),
        format='%Y-%m-%d %H:%M:%S',
        errors='coerce',
    )
    df['value'] = pd.to_numeric(df['value'].astype(str).str.replace(',', '.', regex=False), errors='coerce')
    clean_df = pd.DataFrame({'datetime': df['datetime'], 'value': df['value']}).dropna(subset=['value']).sort_values('datetime')
    return clean_df.rename(columns={'value': label}) if not clean_df.empty else pd.DataFrame(columns=['datetime', label])


def distance_matrix(x0, y0, x1, y1):
    obs = np.vstack((x0, y0)).T
    interp = np.vstack((x1, y1)).T
    d0 = np.subtract.outer(obs[:, 0], interp[:, 0])
    d1 = np.subtract.outer(obs[:, 1], interp[:, 1])
    return np.hypot(d0, d1)


def simple_idw(x, y, z, xi, yi, power=2):
    dist = distance_matrix(x, y, xi, yi)
    weights = 1.0 / (dist + 1e-12) ** power
    weights /= weights.sum(axis=0)
    return np.dot(weights.T, z)


series = {
    'KS': read_location_series(xdata_dir / 'ks_temperaturdata.csv', 'KS'),
    'Norrköping': read_location_series(xdata_dir / 'nor_temperaturdata.csv', 'Norrköping'),
    'Oxelösund': read_location_series(xdata_dir / 'ox_temperaturdata.csv', 'Oxelösund'),
}

# Use the same number of observations from each series for a simple comparison.
min_len = min(len(df) for df in series.values())
if min_len < 2:
    raise RuntimeError('Not enough observations to build an IDW example.')

# Build a combined frame based on row index so the example can be visualised.
frames = []
for label, df in series.items():
    frames.append(df.iloc[:min_len].reset_index(drop=True).rename(columns={label: label}))

combined = pd.concat(frames, axis=1)
combined = combined.loc[:, ~combined.columns.duplicated()].copy()

# Use a few time slices to show the interpolation changing over time.
indices = np.linspace(0, min_len - 1, num=min(3, min_len), dtype=int)

x_coords = np.array([stations[name][0] for name in ['KS', 'Norrköping', 'Oxelösund']], dtype=float)
y_coords = np.array([stations[name][1] for name in ['KS', 'Norrköping', 'Oxelösund']], dtype=float)

x_min, x_max = x_coords.min() - 20, x_coords.max() + 20
y_min, y_max = y_coords.min() - 10, y_coords.max() + 10

nx, ny = 80, 80
xi = np.linspace(x_min, x_max, nx)
yi = np.linspace(y_min, y_max, ny)
xi_grid, yi_grid = np.meshgrid(xi, yi)
xi_flat = xi_grid.ravel()
yi_flat = yi_grid.ravel()

fig, axes = plt.subplots(1, len(indices), figsize=(5 * len(indices), 4.5), squeeze=False)

for ax, idx in zip(axes.flatten(), indices):
    values = np.array([combined.loc[idx, 'KS'], combined.loc[idx, 'Norrköping'], combined.loc[idx, 'Oxelösund']], dtype=float)
    z_grid = simple_idw(x_coords, y_coords, values, xi_flat, yi_flat, power=2)
    z_grid = z_grid.reshape((ny, nx))

    contour = ax.contourf(xi_grid, yi_grid, z_grid, levels=20, cmap='coolwarm')
    ax.scatter(x_coords, y_coords, c=values, cmap='coolwarm', s=90, edgecolors='black')
    for label, x_pos, y_pos in zip(stations.keys(), x_coords, y_coords):
        ax.text(x_pos + 2, y_pos + 1, label, fontsize=9)

    timestamp = combined['datetime'].iloc[idx].strftime('%Y-%m-%d %H:%M') if 'datetime' in combined.columns else f'sample {idx + 1}'
    ax.set_title(f'IDW at {timestamp}')
    ax.set_xlabel('x (relative position)')
    ax.set_ylabel('y (relative position)')
    fig.colorbar(contour, ax=ax, shrink=0.9)

fig.suptitle('IDW interpolation using weather station data from the combined plot')
fig.tight_layout(rect=[0, 0, 1, 0.96])

output_path = Path(__file__).resolve().parent / 'idw_weather_surface.png'
fig.savefig(output_path, dpi=300, bbox_inches='tight')
plt.close(fig)

print(f'IDW plot saved to {output_path}')