from sklearn.preprocessing import MinMaxScaler
import numpy as np
import pandas as pd


def calc_drawdown(data):
    data_dd = data.copy()

    # Plus haut historique cumulatif
    data_dd['cumulative_Max'] = (
        data_dd.groupby('company_name')['close']
        .cummax()
    )
    
    # Drawdown
    data_dd['drawdown'] = (
        data_dd['close'] - data_dd['cumulative_Max']
    ) / data_dd['cumulative_Max']
    
    return data_dd

def max_drawdown(data_dd):

    max_drawdown = (
        data_dd
        .groupby('company_name')['drawdown']
        .min()
        .reset_index(name='maximum drawdown')
    )
    
    return max_drawdown

def risk_metrics(data_fin):

    risk_metrics = (
        data_fin
        .groupby('company_name')
        .agg(
            average_yield=('return', 'mean'),
            annual_volatility=('return', lambda x: x.std() * np.sqrt(252)),
            max_drawdown=('drawdown', 'min')
        )
        .reset_index()
    )
    
    return risk_metrics

def risk_metrics_scaled(risk_metrics):

    scaler = MinMaxScaler()
    
    risk_metrics_scaled = risk_metrics.copy()
    
    risk_metrics_scaled[
        ['annual_volatility', 'max_drawdown']
    ] = scaler.fit_transform(
        risk_metrics[['annual_volatility', 'max_drawdown']]
    )
    
    # Le rendement est positif pour l'investisseur → on l'inverse pour le risque
    risk_metrics_scaled['risk-return'] = scaler.fit_transform(
        -risk_metrics[['average_yield']]
    )
    
    return risk_metrics_scaled

def score_risk_metrics_scaled(risk_metrics_scaled):

    # Score global de risque
    
    risk_metrics_scaled['score_risque'] = (
        0.4 * risk_metrics_scaled['annual_volatility'] +
        0.4 * risk_metrics_scaled['max_drawdown'] +
        0.2 * risk_metrics_scaled['risk-return']
    )
    
    return risk_metrics_scaled