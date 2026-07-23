import csv
import pandas as pd
import matplotlib.pyplot as plt
import matplotlib.cbook as cbook
import numpy as np

# sample data
x = []
y1 = []
y2 = []
y3 = []
y4 = []
y5 = []
y6 = []
yW = []
with open('C:/Users/marie/OneDrive/Dokument/KTH/TIEDB3/IL142X - Examensarbete/Testdata/temperaturdata.csv', 'r') as csvfile:
    plots = csv.reader(csvfile, delimiter=';')
    for row in plots:
        x.append(int(row[0]))
        y1.append(int(row[1]))
        y2.append(int(row[2]))
        y3.append(int(row[3]))
        y4.append(int(row[4]))
        y5.append(int(row[5]))
        y6.append(int(row[6]))
        yW.append(int(row[7]))
        
plt.plot(x, y1, color='r', label='Sensor 1')
plt.plot(x, y2, color='g', label='Sensor 2')
plt.plot(x, y3, color='b', label='Sensor 3')
plt.plot(x, y4, color='y', label='Sensor 4')
plt.plot(x, y5, color='o', label='Sensor 5')
plt.plot(x, y6, color='p', label='Sensor 6')
plt.plot(x, yW, color='t', label='Weather')

plt.xlabel('x-axis')
plt.ylabel('y-axis')
plt.title('Basic Line Plot from CSV')
plt.show()