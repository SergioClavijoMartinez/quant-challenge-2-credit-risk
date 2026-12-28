# uses the functions of the notebook itself, so there are not two versions of them
import json

import matplotlib
import numpy as np
import pandas as pd
import pytest

matplotlib.use('Agg')


@pytest.fixture(scope='module')
def nb():
    # runs only the first cells: imports, data and functions
    with open('model_validation.ipynb', encoding='utf-8') as f:
        cells = [''.join(c['source']) for c in json.load(f)['cells'] if c['cell_type'] == 'code']
    names = {}
    for code in cells:
        exec(code.replace("plt.savefig('figures/data.png', dpi=130)", ''), names)
        if 'def backtest' in code:
            return names
    raise AssertionError('backtest is not in the notebook')


def test_the_past_is_fixed_and_the_future_is_not(nb):
    df = nb['df']
    train, test = nb['remove_covid'](df[:'2020-07-01'], df['2020-10-01':'2022-07-01'])
    assert (train['unemp_fixed']['2020-04-01':] == df['unemployment']['2020-01-01']).all()
    assert (test['unemp_fixed'] == test['unemployment']).all()


def test_the_forecast_does_not_change_if_the_later_data_changes(nb):
    df, fake = nb['df'], nb['df'].copy()
    fake.loc['2021-10-01':, 'unemployment'] = 99
    fake.loc['2020-10-01':, ['mortgages', 'house_price_index']] = 99      # what we want to predict, too
    results = []
    for d in (df, fake):
        train, test = nb['remove_covid'](d[:'2020-07-01'], d['2020-10-01':'2021-07-01'])
        results.append(nb['pred_arimax'](train, test, 'mortgages', ['unemp_fixed']))
    assert np.allclose(results[0], results[1])
    x = ['unemployment', 'house_prices']
    old = [nb['pred_ols'](d[:'2020-07-01'], d['2020-10-01':'2021-07-01'], 'mortgages', x) for d in (df, fake)]
    assert np.allclose(old[0], old[1])


def test_the_models_have_finished(nb):
    known, n = nb['known'], nb['N']
    for k in range(32, -1, -4):
        end = len(known) - n - k
        train, _ = nb['remove_covid'](known.iloc[:end], known.iloc[end:end + n])
        for y in ['mortgages', 'business', 'cards']:
            for x in [['unemp_fixed'], []]:
                assert nb['fit_arimax'](train, y, x).mle_retvals['converged']


def test_error_in_percentage(nb):
    assert nb['mape']([10, 20], [11, 18]) == pytest.approx(10)


def test_data():
    d = pd.read_csv('data/us_delinquency_macro.csv')
    quarters = pd.PeriodIndex(d['quarter'], freq='Q')
    assert (quarters == pd.period_range(quarters[0], quarters[-1], freq='Q')).all()
    assert not d.isna().any().any()
    # the yearly change of house prices can be calculated again from the index
    again = (d['house_price_index'].pct_change(4) * 100).round(2)
    assert (again - d['house_prices'])[4:].abs().max() < 0.02
