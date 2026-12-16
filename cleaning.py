# Аристов Александр Олегович, БИ252

import pandas as pd

df = pd.read_csv('dirty_customers.csv')

def profile(df):
    return pd.DataFrame({
        'тип': df.dtypes,
        'пропуски_%': (df.isna().mean() * 100).round(1),
        'уникальных': df.nunique(),
        'min': df.min(numeric_only=True),
        'max': df.max(numeric_only=True)
    }, index=df.columns)

print(profile(df))

def clean_customers(df):
    df = df.drop(columns='unused_flag').drop_duplicates('customer_id')

    df['full_name'] = df['full_name'].str.split().str.join(' ').str.title()
    full = ['Alice Johnson', 'Bob Smith', 'Carol White', 'David Brown', 'Eve Davis',
            'Frank Miller', 'Grace Wilson', 'Hank Moore', 'Ivy Taylor', 'Jack Anderson']
    df['full_name'] = df['full_name'].replace({n[:-1]: n for n in full})

    df['email'] = df['email'].str.strip().str.lower()
    df['email'] = df['email'].where(df['email'].str.contains('@', na=False))

    age = pd.to_numeric(df['age'], errors='coerce')
    df['age'] = age.where(age.between(0, 120))
    amount = pd.to_numeric(df['order_amount'], errors='coerce')
    df['order_amount'] = amount.where((amount > 0) & (amount < 1000000))

    df['account_status'] = df['account_status'].str.strip().str.lower()
    df['country'] = df['country'].str.lower().replace(
        {'usa': 'USA', 'u.s.a.': 'USA', 'united states': 'USA', 'uk': 'UK', 'united kingdom': 'UK'})

    date = pd.to_datetime(df['signup_date'], format='%Y-%m-%d', errors='coerce')
    for f in ['%d-%m-%Y', '%m/%d/%Y', '%B %d, %Y']:
        date = date.fillna(pd.to_datetime(df['signup_date'], format=f, errors='coerce'))
    df['signup_date'] = date

    df['notes'] = df['notes'].replace('ReciÃ©ved partial refund', 'Received partial refund')
    df['notes'] = df['notes'].replace(['lorem ipsum dolor sit amet', 'sample', 'test', '�� corrupted note �'], pd.NA)
    return df

clean = clean_customers(df)
print(df.shape, '->', clean.shape)
print('повторов email:', clean['email'].dropna().duplicated().sum())
print(profile(clean))

for col in ['full_name', 'account_status', 'country', 'notes']:
    print(clean[col].value_counts(), '\n')

clean.to_csv('clean_customers.csv', index=False)
