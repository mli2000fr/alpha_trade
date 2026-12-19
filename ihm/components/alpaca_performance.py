"""Common-period percentage chart above the individual account selector."""
from datetime import datetime
from zoneinfo import ZoneInfo

import pandas as pd
import plotly.graph_objects as go
import streamlit as st

from ihm.services.alpaca_performance import DEFAULT_START, load_comparison, clear_comparison_cache


def build_figure(curves: pd.DataFrame, labels: dict[str, str]) -> go.Figure:
    figure = go.Figure()
    palette = ['#2563eb', '#0d9488', '#a855f7', '#dc2626', '#475569']
    x = curves.index.tz_convert('America/New_York').tz_localize(None)
    for i, name in enumerate(curves):
        color = {'default':'#2563eb','test1':'#0d9488','test2':'#a855f7','SPY':'#e18412'}.get(name,palette[i % len(palette)])
        last = float(curves[name].iloc[-1])
        label = 'SPY' if name == 'SPY' else labels.get(name, name)
        figure.add_trace(go.Scatter(x=x, y=curves[name], mode='lines+markers',
            name=f'{label} · {last:+.2f} %'.replace('.', ','),
            line=dict(color=color, width=3 if name == 'SPY' else 2), marker=dict(size=4),
            hovertemplate='%{y:+.2f} %<extra>%{fullData.name}</extra>'))
    figure.add_hline(y=0, line_dash='dash', line_color='#94a3b8', line_width=1)
    figure.update_layout(height=420, margin=dict(l=20, r=20, t=15, b=20),
        hovermode='x unified', legend=dict(orientation='h', yanchor='top', y=-.16),
        yaxis=dict(title='Rendement cumulé (%)', ticksuffix=' %', tickformat='.1f', zeroline=False),
        xaxis=dict(title=None, tickformat='%d/%m/%Y', hoverformat='%d/%m/%Y %H:%M'))
    return figure


def render_account_performance(account_ids: tuple[str, ...], labels: dict[str, str]) -> None:
    with st.container(border=True):
        st.subheader('📈 Performance des comptes et de SPY')
        today = datetime.now(ZoneInfo('Europe/Paris')).date()
        date_col, refresh_col = st.columns([3, 1])
        with date_col:
            start = st.date_input('Date de début', value=min(DEFAULT_START, today), max_value=today,
                format='DD/MM/YYYY', key='alpaca_performance_start_date',
                help='Départ à 0 % à l’ouverture de la première séance US à partir de cette date. '
                     'Les points suivants utilisent les clôtures des séances terminées.')
        with refresh_col:
            st.write('')
            if st.button('Actualiser les courbes', key='alpaca_performance_refresh', use_container_width=True):
                clear_comparison_cache()
        try:
            with st.spinner('Lecture des valorisations aux clôtures…'):
                result = load_comparison(account_ids, start)
        except Exception as exc:
            st.warning('Comparaison temporairement indisponible (' + type(exc).__name__ + '). '
                'La consultation individuelle des comptes reste disponible.')
            return
        for account, message in result['errors'].items():
            st.warning(f'{labels.get(account, account)} : {message}')
        curves = result['curves']
        if curves.empty:
            st.info('Aucune séance clôturée ou valorisation qualifiée disponible pour cette période.')
            return
        st.plotly_chart(build_figure(curves, labels), use_container_width=True, key='alpaca_performance_chart')
        start_label = datetime.fromisoformat(result['start']).strftime('%d/%m/%Y')
        end_label = datetime.fromisoformat(result['end']).strftime('%d/%m/%Y')
        st.caption(f'Du {start_label} à l’ouverture au {end_label} à la clôture · {result["session_count"]} séances. '
            'Cliquez sur une légende pour masquer ou afficher une courbe.')
        st.caption('Comptes : cash et positions valorisées aux clôtures, gains/pertes réalisés et latents, '
            'frais comptabilisés inclus. SPY : cours SIP, hors dividendes et frais. '
            'Un compte avec des apports/retraits non qualifiés sur la période n’est pas affiché. '
            'Lecture seule ; aucun ordre. Données mises en cache.')
