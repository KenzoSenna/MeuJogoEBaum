import numpy as np
import pandas as pd

COLUNAS_REMOVER = [
    'AppID', 'Name', 'About the game', 'Reviews', 'Header image',
    'Website', 'Support url', 'Support email', 'Metacritic url',
    'Notes', 'Developers', 'Publishers', 'Screenshots', 'Movies',
    'Full audio languages', 'Discount', 'DLC count',
    'Positive', 'Negative', 'Recommendations', 'Peak CCU',
    'User score', 'Metacritic score', 'Score rank',
    'Average playtime forever', 'Average playtime two weeks',
    'Median playtime forever', 'Median playtime two weeks'
]


def limpar(df):
    df = df.copy()
    df = df.drop_duplicates()
    df = df.drop(columns=COLUNAS_REMOVER, errors='ignore')

    # extraindo o mês de lançamento quando vier como data em texto
    if not pd.api.types.is_numeric_dtype(df['Release date']):
        datas = pd.to_datetime(df['Release date'], format='mixed', errors='coerce')
        df['Release date'] = datas.dt.month

    # '[]' em Supported languages é ausente disfarçado -> vira NaN e conta a qtd de idiomas
    if not pd.api.types.is_numeric_dtype(df['Supported languages']):
        df['Supported languages'] = df['Supported languages'].replace('[]', np.nan)
        df['Supported languages'] = df['Supported languages'].str.split(',').str.len()

    # pegando o gênero, categoria e tag principal de cada jogo
    df['Genres'] = df['Genres'].str.split(',').str[0].str.strip()
    df['Categories'] = df['Categories'].str.split(',').str[0].str.strip()
    df['Tags'] = df['Tags'].str.split(',').str[0].str.strip()

    # padronizando plataformas como texto
    df['Windows'] = df['Windows'].astype(str)
    df['Mac'] = df['Mac'].astype(str)
    df['Linux'] = df['Linux'].astype(str)

    # limites de domínio para valores irreais
    df.loc[(df['Price'] < 0) | (df['Price'] > 200), 'Price'] = np.nan
    df.loc[(df['Achievements'] < 0) | (df['Achievements'] > 500), 'Achievements'] = np.nan

    # agrupando idade mínima em faixas
    if pd.api.types.is_numeric_dtype(df['Required age']):
        df['Required age'] = pd.cut(
            df['Required age'],
            bins=[-1, 0, 12, 15, 17, 100],
            labels=['Livre', '10+', '13+', '16+', '18+']
        ).astype(object)

    return df
