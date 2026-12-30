import matplotlib.pyplot as plt
import seaborn as sns
import pathlib
import sys
import plotly.graph_objs as go
import plotly.offline as pyo
from plotly.offline import init_notebook_mode, iplot, plot
import numpy as np
from src.finance_metrics import max_drawdown

def skewness_degree_data(data):
    
    sns.set_style("darkgrid")

    numerical_columns = data.select_dtypes(include=["int64", "float64"]).columns
    
    plt.figure(figsize=(14, len(numerical_columns) * 3))
    for idx, feature in enumerate(numerical_columns, 1):
        plt.subplot(len(numerical_columns), 3, idx)
        sns.histplot(data[feature], kde=True)
        plt.title(f"{feature} | Skewness: {round(data[feature].skew(), 2)}")
    
    plt.tight_layout()
    plt.show()


def trend_analysis(data):
    
    sns.set_style("white")

    companies = data['company_name'].unique()
    n_companies = len(companies)
    
    rows = 3
    cols = 3
    
    fig, axes = plt.subplots(
        rows, cols,
        figsize=(18, 12),
        sharex=True,
        sharey=True
    )
    
    axes = axes.flatten()
    
    for i, company in enumerate(companies):
        ax = axes[i]
    
        company_data = data.loc[data['company_name'] == company].copy()
    
        company_data['MA_30'] = company_data['close'].rolling(30).mean()
        company_data['MA_90'] = company_data['close'].rolling(90).mean()
    
        sns.lineplot(ax=ax, data=company_data, x='date', y='close', label='close', color='orange')
        sns.lineplot(ax=ax, data=company_data, x='date', y='open', label='open', color='blue')
        sns.lineplot(ax=ax, data=company_data, x='date', y='MA_30', label='MA_30', color='red')
        sns.lineplot(ax=ax, data=company_data, x='date', y='MA_90', label='MA_90', color='green')
    
        ax.set_title(company)
        ax.set_xlabel('')
        ax.set_ylabel('')

        ax.set_facecolor('white')
        ax.grid(True, linestyle='--', alpha=0.4)
    
    for j in range(i + 1, rows * cols):
        fig.delaxes(axes[j])
    
    handles, labels = axes[0].get_legend_handles_labels()
    fig.legend(
        handles, labels,
        loc='upper center',
        ncol=4,
        fontsize=11,
        frameon=False
    )
    
    plt.tight_layout(rect=[0, 0, 1, 0.93])
    plt.show()

def volatility_assessment(data):
    
    sns.set_style("white")

    companies = data['company_name'].unique()
    
    rows = 3
    cols = 3
    
    fig, axes = plt.subplots(
        rows, cols,
        figsize=(18, 12),
        sharex=True,
        sharey=True
    )
    
    axes = axes.flatten()
    
    for i, company in enumerate(companies):
        ax = axes[i]
    
        company_data = data.loc[data['company_name'] == company].copy()
        company_data = company_data.sort_values("date")
    
        # Rendements journaliers
        company_data['return'] = company_data['close'].pct_change()
    
        # Volatilité glissante (30 jours)
        company_data['volatility_30'] = company_data['return'].rolling(30).std()
    
        sns.lineplot(
            ax=ax,
            data=company_data,
            x='date',
            y='volatility_30',
            label='volatilité 30j'
        )
    
        ax.set_title(company)
        ax.set_xlabel('')
        ax.set_ylabel('')

        ax.set_facecolor('white')
        ax.grid(True, linestyle='--', alpha=0.4)
    
    for j in range(i + 1, rows * cols):
        fig.delaxes(axes[j])
    
    handles, labels = axes[0].get_legend_handles_labels()
    fig.legend(
        handles, labels,
        loc='upper center',
        ncol=1,
        fontsize=11,
        frameon=False
    )
    
    plt.tight_layout(rect=[0, 0, 1, 0.93])
    plt.show()


def mean_volatility(data):
    vol_annualized = (
        data
        .sort_values("date")
        .assign(Return=lambda x: x.groupby('company_name')['close'].pct_change())
        .groupby('company_name')['Return']
        .std()
        .reset_index(name='daily volatility')
    )
    
    vol_annualized['annualized volatility'] = vol_annualized['daily volatility'] * np.sqrt(252)
    
    return vol_annualized


def annualized_volatility(data):

    vol_annualized = (
        data
        .sort_values("date")
        .assign(Return=lambda x: x.groupby('company_name')['close'].pct_change())
        .groupby('company_name')['Return']
        .std()
        .reset_index(name='daily volatility')
    )
    
    vol_annualized['annualized volatility'] = vol_annualized['daily volatility'] * np.sqrt(252)
    
    plt.figure(figsize=(10, 6))
    
    sns.barplot(
        data=vol_annualized,
        x='company_name',
        y='annualized volatility'
    )
    
    plt.title("annualized volatility by entreprise")
    plt.xlabel("")
    plt.ylabel("annualized volatility")
    plt.xticks(rotation=45)
    plt.tight_layout()
    plt.show()


def trend_vs_volatility(data):
    
    sns.set_style("whitegrid")

    companies = data['company_name'].unique()
    
    rows = 3
    cols = 3
    
    fig, axes = plt.subplots(
        rows, cols,
        figsize=(18, 12),
        sharex=True
    )
    
    axes = axes.flatten()
    
    for i, company in enumerate(companies):
        ax_price = axes[i]
    
        company_data = (
            data[data['company_name'] == company]
            .sort_values('date')
            .copy()
        )
    
        # === TENDANCE ===
        company_data['MA_30'] = company_data['close'].rolling(30).mean()
    
        # === VOLATILITÉ ===
        company_data['return'] = company_data['close'].pct_change()
        company_data['volatility_30'] = company_data['return'].rolling(30).std()
    
        # Axe gauche : Prix & tendance
        sns.lineplot(
            ax=ax_price,
            data=company_data,
            x='date',
            y='close',
            label='close',
            color='orange'
        )
    
        sns.lineplot(
            ax=ax_price,
            data=company_data,
            x='date',
            y='MA_30',
            label='MA 30',
            color='red'
        )
    
        ax_price.set_ylabel('Prix')
    
        # Axe droit : Volatilité
        ax_vol = ax_price.twinx()
        sns.lineplot(
            ax=ax_vol,
            data=company_data,
            x='date',
            y='volatility_30',
            label='volatility 30j',
            linestyle='--'
        )
    
        ax_vol.set_ylabel('volatility')
    
        ax_price.set_title(company)
        ax_price.set_xlabel('')
    
    # Supprimer les subplots vides
    for j in range(i + 1, rows * cols):
        fig.delaxes(axes[j])
    
    # === LÉGENDE GLOBALE ===
    lines_1, labels_1 = axes[0].get_legend_handles_labels()
    lines_2, labels_2 = axes[0].twinx().get_legend_handles_labels()
    
    fig.legend(
        lines_1 + lines_2,
        labels_1 + labels_2,
        loc='upper center',
        ncol=3,
        fontsize=11,
        frameon=False
    )
    
    plt.tight_layout(rect=[0, 0, 1, 0.93])
    plt.show()

def correlation(data):

    numerical_features = data.select_dtypes(include=['float64', 'int64'])

    # Select numerical features
    # Compute correlation matrix
    corr_matrix = numerical_features.corr()
    
    # Plot heatmap
    sns.heatmap(
        corr_matrix, annot=True, fmt=".2f", annot_kws={"size": 10},
        cmap="coolwarm", vmin=-1, vmax=1
    )
    
    plt.title("Correlation Matrix", fontsize=14)
    plt.show()


def trading_distribution(data):
    traces = []

    for company in data['company_name'].unique():
        company_data = data[data['company_name'] == company]
        trace = go.Scatter(
            x=company_data['date'],
            y=company_data['volume'],
            mode='lines',
            name=company
        )
        traces.append(trace)
        
    # Define layout
    layout = go.Layout(
        title='Stock volume distribution of the top 7 companies',
        xaxis=dict(title='date'),
        yaxis=dict(title='volume')
    )
    
    # Create figure
    fig = go.Figure(data=traces, layout=layout)
    
    # Show the figure
    fig.show(renderer='iframe')


def open_close_price(data):

    # Compute the differences
    data['diff_OpenClose'] = data['open'] - data['close']
    data['diff_HighLow'] = data['high'] - data['low']
    
    # Group by year and company
    Close_open = data.groupby(['date', 'company_name'])['diff_OpenClose'].mean().reset_index()
    High_low = data.groupby(['date', 'company_name'])['diff_HighLow'].mean().reset_index()
    
    # Pivot the data for display
    pivot_open = Close_open.pivot_table(index='date', columns='company_name', values='diff_OpenClose', aggfunc='mean')
    pivot_High = High_low.pivot_table(index='date', columns='company_name', values='diff_HighLow', aggfunc='mean')
    # Create line chart for diff_OpenClose over time
    traces = []
    
    for company in Close_open['company_name'].unique():
        company_data = Close_open[Close_open['company_name'] == company]
        trace = go.Scatter(
            x=company_data['date'],
            y=company_data['diff_OpenClose'],
            mode='lines+markers',
            name=company
        )
        traces.append(trace)
    
    # Define layout
    layout = go.Layout(
        title='Historical Open and Close Price Difference of the Selected Companies',
        xaxis=dict(title='Year'),
        yaxis=dict(title='Average (Open - Close) Price Difference'),
        hovermode='closest'
    )
    
    # Create and plot figure
    fig = go.Figure(data=traces, layout=layout)
    fig.show(renderer='iframe')
    
    # Display pivot table
    print("")
    print("The Average difference of stock market between Open and Close distribution of each company")
    pivot_open[:11]


def high_low_price(data):

    # Group and sort volume data
    volume_df = data.groupby(['company_name'])['volume'].sum().reset_index().sort_values(by='volume', ascending=False)
    
    # Create bar trace
    trace = go.Bar(
        x=volume_df['company_name'],
        y=volume_df['volume'],
        marker=dict(color='skyblue')  # Optional: static color, or use dynamic if needed
    )
    
    # Define layout
    layout = go.Layout(
        title='Stock Volume Distribution of the Top 7 Companies',
        xaxis=dict(title='company'),
        yaxis=dict(title='total Volume')
    )
    
    # Create figure
    fig = go.Figure(data=[trace], layout=layout)
    
    # Plot
    fig.show(renderer='iframe')


def top_price_companies(data):

    # Create a line trace for each company
    traces = []
    
    for company in data['company_name'].unique():
        company_data = data[data['company_name'] == company]
        trace = go.Scatter(
            x=company_data['date'],
            y=company_data['close'],
            mode='lines',
            name=company
        )
        traces.append(trace)
    
    # Define layout
    layout = go.Layout(
        title='Historical Close Prices of the Top 7 Companies',
        xaxis=dict(title='Date'),
        yaxis=dict(title='Close Price'),
        hovermode='closest'
    )
    
    # Create and display figure
    fig = go.Figure(data=traces, layout=layout)
    fig.show(renderer='iframe')

def vis_drawdown(data_dd):

    sns.set_style("whitegrid")

    companies = data_dd['company_name'].unique()
    rows, cols = 3, 3
    
    fig, axes = plt.subplots(rows, cols, figsize=(18, 12), sharex=True, sharey=True)
    axes = axes.flatten()
    
    for i, company in enumerate(companies):
        ax = axes[i]
    
        company_data = data_dd[data_dd['company_name'] == company]
    
        sns.lineplot(
            ax=ax,
            data=company_data,
            x='date',
            y='drawdown',
            label='drawdown'
        )
    
        ax.axhline(0, linestyle='--', alpha=0.5)
        ax.set_title(company)
        ax.set_xlabel('')
        ax.set_ylabel('')
    
    # Supprimer les subplots vides
    for j in range(i + 1, rows * cols):
        fig.delaxes(axes[j])
    
    handles, labels = axes[0].get_legend_handles_labels()
    fig.legend(handles, labels, loc='upper center', frameon=False)
    
    plt.tight_layout(rect=[0, 0, 1, 0.93])
    plt.show()


def vis_max_drawdown(max_drawdown) :

    plt.figure(figsize=(10, 6))
    
    sns.barplot(
        data=max_drawdown,
        x='company_name',
        y='maximum drawdown'
    )
    
    plt.title("Maximum Drawdown by entreprise")
    plt.xlabel("")
    plt.ylabel("Maximum Drawdown")
    plt.xticks(rotation=45)
    plt.tight_layout()
    plt.show()

    
def data_fin(data):

    data_fin = data.sort_values("date").copy()
    
    # Rendements journaliers
    data_fin['return'] = (
        data_fin.groupby('company_name')['close']
        .pct_change()
    )
    
    # Plus haut historique
    data_fin['cumulative_Max'] = (
        data_fin.groupby('company_name')['close']
        .cummax()
    )
    
    # Drawdown
    data_fin['drawdown'] = (
        data_fin['close'] - data_fin['cumulative_Max']
    ) / data_fin['cumulative_Max']
    
    return data_fin



def ranking(score_risk_metrics_scaled):

    # Classement final

    ranking = (
        score_risk_metrics_scaled
        .sort_values('score_risque')
        .reset_index(drop=True)
    )
    
    return ranking


def profile_risk(ranking):
    
    def risk_profile(score):
        if score < 0.33:
            return "Low risk 🟢"
        elif score < 0.66:
            return "Moderate risk 🟡"
        else:
            return "High risk 🔴"
    
    ranking['profil de risque'] = ranking['score_risque'].apply(risk_profile)
        
    return ranking


def vis_ranking(ranking):

    plt.figure(figsize=(10, 6))
    
    sns.barplot(
        data=ranking,
        x='company_name',
        y='score_risque'
    )
    
    plt.title("Final ranking of companies by risk profile")
    plt.xlabel("")
    plt.ylabel("Overall risk score")
    plt.xticks(rotation=45)
    plt.tight_layout()
    plt.show()
