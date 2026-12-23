# Лабораторная работа №2. Pandas и основы python
# Вариант 2: y = cos(x1 + x2), диапазон 1-10

import numpy as np
import pandas as pd
import matplotlib.pyplot as plt

# 1. Генерация csv с x1, x2, y через linspace (симметричная сетка 25x25 = 625 строк)
n = 25
x1 = np.tile(np.linspace(1, 10, n), n)   # n значений, повторённых n раз
x2 = np.repeat(np.linspace(1, 10, n), n) # n значений, каждое по n раз
y = np.cos(x1 + x2)

df = pd.DataFrame({'x1': x1, 'x2': x2, 'y': y})
df.to_csv('data.csv', index=False)

# 2. Чтение файла и графики y(x1) при x2=const и y(x2) при x1=const
df = pd.read_csv('data.csv')

const_x2 = df['x2'].iloc[0]
const_x1 = df['x1'].iloc[0]

plt.figure(figsize=(12, 5))

plt.subplot(1, 2, 1)
mask = (df['x2'] - const_x2).abs() < 1e-9
plt.plot(df.loc[mask, 'x1'], df.loc[mask, 'y'], 'o', markersize=5)
plt.xlabel('x1')
plt.ylabel('y')
plt.title(f'y(x1) при x2 = {const_x2:.2f}')
plt.grid(True)

plt.subplot(1, 2, 2)
mask = (df['x1'] - const_x1).abs() < 1e-9
plt.plot(df.loc[mask, 'x2'], df.loc[mask, 'y'], 'o', markersize=5)
plt.xlabel('x2')
plt.ylabel('y')
plt.title(f'y(x2) при x1 = {const_x1:.2f}')
plt.grid(True)

plt.tight_layout()
plt.show()

# 3. Среднее, минимальное и максимальное значения для каждого столбца
for col in ['x1', 'x2', 'y']:
    print(f'{col}: mean = {df[col].mean():.4f}, '
          f'min = {df[col].min():.4f}, max = {df[col].max():.4f}')

# 4. Строки, где x1 < mean(x1) или x2 < mean(x2)
filtered = df[(df['x1'] < df['x1'].mean()) | (df['x2'] < df['x2'].mean())]
filtered.to_csv('filtered.csv', index=False)
print(f'\nСохранено {len(filtered)} строк в filtered.csv')

# 5. 3D график y(x1, x2) в отдельном окне
fig = plt.figure('3D: y = cos(x1 + x2)')
ax = fig.add_subplot(111, projection='3d')
X1, X2 = np.meshgrid(np.linspace(1, 10, 100), np.linspace(1, 10, 100))
ax.plot_surface(X1, X2, np.cos(X1 + X2), cmap='viridis')
ax.set_xlabel('x1')
ax.set_ylabel('x2')
ax.set_zlabel('y')
plt.show()
