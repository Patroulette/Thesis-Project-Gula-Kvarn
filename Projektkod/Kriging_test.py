import pandas as pd
import matplotlib.pyplot as plt
import xlrd
from pykrige import OrdinaryKriging
import numpy as np

# Importing Libraries & Data
df = pd.read_csv('Data/Xeek Force 2020/Xeek_2020_Balder_DTC_AVG.csv')
df

# Visualising the Spatial Locations of Wells
plt.scatter(df['Longitude'], df['Latitude'], c=df['DTC'])

cm = plt.cm.get_cmap('viridis')

plt.figure(figsize=(10,10))
scatter = plt.scatter(df['LON'], df['LAT'], c=df['DTC_MEAN'], cmap=cm, s=50)

plt.colorbar(scatter)

plt.xlabel('Longitude')
plt.ylabel('Latitude')
plt.show()


# Applying Kriging
OK = OrdinaryKriging(x=df['LON'], 
                      y=df['LAT'], 
                      z=df['DTC_MEAN'],
                      variogram_model='exponential',
                      verbose=True, enable_plotting=True,
                      coordinates_type='geographic')


# Displaying the Kriging Results
grid_lat = np.arange(57.5, 62, 0.01, dtype='float64')
grid_long = np.arange(1.5, 4.5, 0.01,dtype='float64')

zstar, ss = OK.execute('grid', grid_long, grid_lat)

fig, ax = plt.subplots(figsize=(10,10))

image = ax.imshow(zstar, extent=(1.5, 4.5, 57.5, 62), origin='lower')

ax.set_xlabel('Longitude', fontsize=14, fontweight='bold')
ax.set_ylabel('Latitude', fontsize=14, fontweight='bold')

scatter = ax.scatter(x=df['LON'], y=df['LAT'], color='black')

colorbar = fig.colorbar(image)

colorbar.set_label('DTC (us/ft)', fontsize=14, fontweight='bold')

plt.show()

# Visualising Kriging Uncertainty
fig, ax = plt.subplots(figsize=(10,10))

image = ax.imshow(ss, extent=(1.5, 4.5, 57.5, 62), origin='lower')

ax.set_xlabel('Longitude', fontsize=14, fontweight='bold')
ax.set_ylabel('Latitude', fontsize=14, fontweight='bold')

scatter = ax.scatter(x=df['LON'], y=df['LAT'], color='black')

colorbar = fig.colorbar(image)

colorbar.set_label('DTC (us/ft)', fontsize=14, fontweight='bold')

plt.show()