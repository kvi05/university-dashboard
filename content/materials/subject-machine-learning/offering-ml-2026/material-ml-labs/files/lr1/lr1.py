# -*- coding: utf-8 -*-
"""Лабораторная работа №1: анализ пассажиров "Титаника"."""
import numpy as np
import pandas as pd

pd.set_option("display.precision", 2)

data = pd.read_csv('titanic_train.csv', index_col='PassengerId')

print(data.head(5))
print(data.describe())

# Примеры из ноутбука
print(data[(data['Embarked'] == 'C') & (data.Fare > 200)].head())
print(data[(data['Embarked'] == 'C') & (data['Fare'] > 200)]
      .sort_values(by='Fare', ascending=False).head())


def age_category(age):
    """< 30 -> 1, [30, 55) -> 2, >= 55 -> 3"""
    if age < 30:
        return 1
    elif age < 55:
        return 2
    else:
        return 3


data['Age_category'] = data['Age'].apply(age_category)

# 1. Сколько мужчин / женщин находилось на борту?
print('')
print('1. Мужчин/женщин:', data['Sex'].value_counts().to_dict())

# 2. Доля выживших пассажиров (в %, 2 знака)
print('')
print('2. Доля выживших: {:.2f}%'.format(100 * data['Survived'].mean()))

# 3. Доля выживших по полу
print('')
print('3. Доля выживших по полу:',
      (100 * data.groupby('Sex')['Survived'].mean()).round(2).to_dict())

# 4. Первая буква имени (Title) и средний возраст мужчин по титулам
data['Title'] = data['Name'].str.extract(r',\s*([^\.]+)\.', expand=False)
print('')
print('4. Средний возраст мужчин по титулам:')
print(data[data['Sex'] == 'male'].groupby('Title')['Age'].mean().round(2))

# 5. Доля выживших среди моложе 30 и старше 60
young = data[data['Age'] < 30]['Survived'].mean()
old = data[data['Age'] > 60]['Survived'].mean()
print('')
print('5. <30: {:.1f}%, >60: {:.1f}%'.format(100 * young, 100 * old))

# 6. Доля выживших по полу (вопрос аналогичен 3)
print('')
print('6. Женщины: {:.1f}%, мужчины: {:.1f}%'.format(
    100 * data[data['Sex'] == 'female']['Survived'].mean(),
    100 * data[data['Sex'] == 'male']['Survived'].mean()))

# 7. Самое популярное имя мужчины на борту
male_names = data.loc[data['Sex'] == 'male', 'Name']
first_names = male_names.str.extract(r'Mr\.\s+(\w+)', expand=False).dropna()
print('')
print('7. Самое популярное мужское имя:', first_names.value_counts().index[0])

# 8. Средний возраст мужчин / женщин по классу (Pclass)
print('')
print('8. Средний возраст по Pclass и полу:')
print(data.pivot_table(index='Pclass', columns='Sex',
                       values='Age', aggfunc='mean').round(2))
