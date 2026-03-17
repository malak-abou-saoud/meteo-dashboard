import streamlit as st
import plotly.express as px
import pandas as pd
from data import generer_donnees


st.set_page_config(page_title='Températures', page_icon='��', layout='wide')


df = generer_donnees()


st.title('�� Analyse des Températures')
st.divider()


# ── Filtres sidebar ─────────────────────────────────────────
st.sidebar.header('�� Filtres')


villes_dispo = sorted(df['ville'].unique())
villes_sel = st.sidebar.multiselect(
 'Villes à afficher',
 options=villes_dispo,
 default=villes_dispo # Toutes sélectionnées par défaut
)


dates = sorted(df['date'].unique())
date_debut, date_fin = st.sidebar.select_slider(
 'Période',
 options=dates,
 value=(dates[0], dates[-1]) # Slider à deux poignées
)


# ── Filtrage des données ─────────────────────────────────────
masque = (
 df['ville'].isin(villes_sel) &
 (df['date'] >= date_debut) &

 (df['date'] <= date_fin)
)
df_filtre = df[masque]


if df_filtre.empty:
 st.warning('Aucune donnée pour cette sélection. Ajustez les filtres.')
 st.stop() # Arrête l'exécution de la page ici

# ── Graphique 1 : Évolution temp_max par ville ───────────────
st.subheader('�� Évolution des températures maximales')


fig1 = px.line(
 df_filtre,
 x='date',
 y='temp_max',
 color='ville', # Une ligne par ville
 markers=True, # Points visibles
 title='Températures maximales — Évolution 30 jours',
 labels={'temp_max': 'Temp. Max (°C)', 'date': 'Date', 'ville': 'Ville'},
)
fig1.update_layout(hovermode='x unified') # Tooltip groupé
st.plotly_chart(fig1, use_container_width=True)


# ── Graphique 2 : Box plot comparaison ──────────────────────
col1, col2 = st.columns(2)


with col1:
 st.subheader('�� Distribution des températures')
 fig2 = px.box(
 df_filtre,

 x='ville',
 y='temp_max',
 color='ville',
 title='Dispersion des temp. max par ville',
 )
 st.plotly_chart(fig2, use_container_width=True)


with col2:
 st.subheader('�� Écart jour/nuit moyen')
 # Calcul écart thermique
 df_ecart = df_filtre.groupby('ville').apply(
 lambda x: (x['temp_max'] - x['temp_min']).mean()
 ).reset_index()
 df_ecart.columns = ['ville', 'ecart_moy']


 fig3 = px.bar(
 df_ecart,
 x='ville',
 y='ecart_moy',
 color='ecart_moy',
 color_continuous_scale='RdYlGn_r',
 title='Écart thermique moyen jour/nuit (°C)',
 )
 st.plotly_chart(fig3, use_container_width=True)


# ── Statistiques récap ───────────────────────────────────────
st.divider()

st.subheader('�� Statistiques de la période')
stats = df_filtre.groupby('ville')['temp_max'].agg(
 Moyenne='mean', Maximum='max', Minimum='min'

).round(1)
st.dataframe(stats, use_container_width=True)

