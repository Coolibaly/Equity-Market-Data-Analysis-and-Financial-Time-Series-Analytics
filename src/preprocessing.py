import numpy as np
import pandas as pd


def clean_data(data):
    data = data.copy()
    data.columns = data.columns.str.lower()
    data.dropna(inplace=True)
    return data

def filter_companies(data):
    mapping = {
        'AAPL': 'Apple',
        'MSFT': 'Microsoft',
        'GOOGL': 'Google',
        'AMZN': 'Amazon',
        'META': 'Meta',
        'TSLA': 'Tesla',
        'NKE': 'Nike'
    }

    data = data[data['company'].isin(mapping.keys())].copy()
    data['company_name'] = data['company'].map(mapping)
    data.drop(columns='company', inplace=True)

    return data