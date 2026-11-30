import pandas as pd
import numpy as np

pd.set_option('display.width', 250)
pd.set_option('display.max_columns', 30)
pd.set_option('display.max_rows', 100)


# 7
print('ЗАДАЧА 7')
df = pd.read_csv('orders.csv')
print('Исходная таблица:', df.shape)
print(df.head())

df1 = df.copy()
df1['client_clean'] = df1['client'].str.strip().str.title()
df1['city_clean'] = df1['city'].str.strip().str.title()
df1['category_clean'] = df1['category'].str.strip().str.lower()
df1['product_clean'] = df1['product'].str.strip().str.upper()
df1['revenue'] = (df1['qty'] * df1['price'] * (1 - df1['discount'])).round(2)

print('\ndf1:')
print(df1[['order_id', 'client_clean', 'city_clean', 'category_clean', 'product_clean', 'revenue']].head(12))


# 8
print('\n\nЗАДАЧА 8')
df2 = df1.copy()
df2['revenue_rank'] = df2['revenue'].rank(method='dense', ascending=False).astype(int)
df2 = df2.sort_values(['revenue', 'order_date'], ascending=[False, True])
df2 = df2.reset_index(drop=True)

print('\ndf2 (по убыванию revenue, при равенстве - по возрастанию order_date):')
print(df2[['order_id', 'order_date', 'client_clean', 'revenue', 'revenue_rank']])


# 9
print('\n\nЗАДАЧА 9')
df3 = df2.copy()
df3['order_date'] = pd.to_datetime(df3['order_date'])
df3['order_year'] = df3['order_date'].dt.year
df3['order_month'] = df3['order_date'].dt.month
df3['order_quarter'] = df3['order_date'].dt.quarter
df3['order_weekday'] = df3['order_date'].dt.day_name()
df3['is_weekend'] = df3['order_date'].dt.day_of_week>= 5
df3['delivery_date'] = df3['order_date'] + pd.to_timedelta(df3['delivery_days'], unit='D')
df3['days_to_month_end'] = df3['order_date'].dt.days_in_month - df3['order_date'].dt.day

print('\nТип order_date:', df3['order_date'].dtype)
print(df3[['order_id', 'order_date', 'order_year', 'order_month', 'order_quarter', 'order_weekday',
           'is_weekend', 'delivery_days', 'delivery_date', 'days_to_month_end']].head(12))


# 10
print('\n\nЗАДАЧА 10')
keys = ['client_clean', 'order_date', 'product_clean']
df4 = df3.copy()
df4['duplicate_group_flag'] = df4.duplicated(subset=keys, keep=False)

print('\nСтроки, входящие в группы дублей:')
print(df4[df4['duplicate_group_flag']].sort_values(keys)[['order_id'] + keys + ['revenue']])

df4 = df4.sort_values('revenue', ascending=False)
df4 = df4.drop_duplicates(subset=keys, keep='first')
df4 = df4.sort_values('order_id').reset_index(drop=True)

print('\nСтрок было:', len(df3), '| стало:', len(df4))
print('Оставшиеся строки из групп дублей:')
print(df4[df4['duplicate_group_flag']][['order_id'] + keys + ['revenue']])


# 11
print('\n\nЗАДАЧА 11')
df5 = df4.copy()
df5['revenue_segment'] = pd.cut(df5['revenue'],
                                bins=[0, 1000, 5000, 20000, np.inf],
                                labels=['low', 'medium', 'high', 'vip'],
                                right=False)

status_map = {
    'new': 'новый',
    'paid': 'оплачен',
    'shipped': 'отправлен',
    'cancelled': 'отменён',
    'returned': 'возврат'
}
df5['status_ru'] = df5['status'].map(status_map)
df5['promo_used'] = df5['promo_code'] != 'NO_PROMO'

print(df5[['order_id', 'revenue', 'revenue_segment', 'status', 'status_ru', 'promo_code', 'promo_used']])
print('\nКоличество заказов по сегментам:')
print(df5['revenue_segment'].value_counts())


# 12
print('\n\nЗАДАЧА 12')


def get_priority(row):
    if row['status'] == 'cancelled' or row['status'] == 'returned':
        return 'archive'
    elif row['revenue'] >= 20000 and row['delivery_days'] <= 3:
        return 'A'
    elif row['revenue'] >= 5000:
        return 'B'
    else:
        return 'C'


df6 = df5.copy()
df6['priority'] = df6.apply(get_priority, axis=1)
df6['manager_email'] = df6['manager'].str.lower().str.replace(' ', '.') + '@shop.ru'
df6['final_comment'] = df6['client_clean'] + ': ' + df6['priority'] + ', ' + df6['revenue_segment'].astype(str)

print(df6[['order_id', 'status', 'revenue', 'delivery_days', 'priority', 'manager_email', 'final_comment']])
print('\nКоличество заказов по приоритетам:')
print(df6['priority'].value_counts())

df6.to_csv('orders_final.csv', index=False, encoding='utf-8-sig')
print('\nИтог сохранён в orders_final.csv:', df6.shape)
