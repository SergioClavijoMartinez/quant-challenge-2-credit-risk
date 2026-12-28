# Downloads the series from FRED (Federal Reserve of St. Louis) and builds the quarterly table
# The notebook does not need it, the table is already in data/
# Run it in your computer, FRED does not answer to some servers

import io
import time
import urllib.request

import pandas as pd

SERIES = {
    'cards': 'DRCCLACBS',
    'mortgages': 'DRSFRMACBS',
    'business': 'DRBLACBS',
    'unemployment': 'LRUN64TTUSQ156S',
    'house_price_index': 'USSTHPI',
    # % of banks that ask for more to lend to companies, minus the % that ask for less
    'lending_standards': 'DRTSCILM',
}
START, END = '1991Q1', '2026Q3'


def download(code):
    url = f'https://fred.stlouisfed.org/graph/fredgraph.csv?id={code}'
    request = urllib.request.Request(url, headers={'User-Agent': 'quant-challenge-2-credit-risk'})
    with urllib.request.urlopen(request, timeout=60) as r:
        d = pd.read_csv(io.BytesIO(r.read()), na_values='.')
    d.columns = ['date', 'value']
    d.index = pd.PeriodIndex(d['date'], freq='Q')
    time.sleep(1)
    return d['value']


if __name__ == '__main__':
    table = pd.DataFrame({name: download(code) for name, code in SERIES.items()})
    table['unemployment'] = table['unemployment'].round(2)
    table['house_prices'] = (table['house_price_index'].pct_change(4, fill_method=None) * 100).round(2)
    table = table[START:END]
    table = table[['cards', 'mortgages', 'business', 'unemployment', 'house_price_index', 'house_prices', 'lending_standards']]
    table.index.name = 'quarter'
    table.to_csv('data/us_delinquency_macro.csv')
    print(table.tail(3))
    print('empty values:', table.isna().sum().to_dict())
