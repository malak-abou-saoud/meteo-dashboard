import streamlit as st
import pandas as pd
import plotly.express as px
from data import generer_donnees, VILLES
st.set_page_config(
page_title='Météo Maroc Dashboard',
page_icon='🌤',
layout='wide' # ← layout wide = utilise toute la largeur
)
# ── Chargement des données ──────────────────────────────────
df = generer_donnees()
# ── En-tête ─────────────────────────────────────────────────
st.title('🌤 Météo Maroc — Tableau de Bord')
st.caption('Données simulées pour 5 villes · Juin 2024')
st.divider()
# ── Sélecteur de date dans la sidebar ───────────────────────
st.sidebar.header('🗓 Filtres globaux')
dates = sorted(df['date'].unique())
date_choisie = st.sidebar.select_slider(
    'Sélectionner une date',
    options=dates,
    value=dates[0]  # Première date par défaut
)
show_temp_min = st.sidebar.checkbox('Afficher temp. minimales', value=False)
# Sauvegarde en session_state pour que les autres pages y accèdent
st.session_state['date_choisie'] = date_choisie
# ── Données du jour sélectionné ─────────────────────────────
df_jour = df[df['date'] == date_choisie]
st.subheader(f'📅 Conditions du {date_choisie}')
# ── KPI en haut de page ──────────────────────────────────────
if not df_jour.empty:
    row_hottest = df_jour.loc[df_jour['temp_max'].idxmax()]
    row_coldest = df_jour.loc[df_jour['temp_min'].idxmin()]
    amplitude_max = (df_jour['temp_max'] - df_jour['temp_min']).max()
    kpi1, kpi2, kpi3 = st.columns(3)
    kpi1.metric('Ville la plus chaude', f"{row_hottest['ville']} ({row_hottest['temp_max']:.1f} °C)")
    kpi2.metric('Ville la plus froide', f"{row_coldest['ville']} ({row_coldest['temp_min']:.1f} °C)")
    kpi3.metric('Amplitude max', f"{amplitude_max:.1f} °C")

# ── 1ère figure : températures max (et min) par ville ─────────
if not df_jour.empty:
    fig1 = px.line(
        df_jour,
        x='ville',
        y='temp_max',
        markers=True,
        title='Températures maximales par ville',
        labels={'temp_max': 'Température (°C)', 'ville': 'Ville'}
    )
    fig1.update_traces(name='Temp max')
    if show_temp_min:
        fig1.add_scatter(
            x=df_jour['ville'],
            y=df_jour['temp_min'],
            mode='lines+markers',
            name='Temp min'
        )
    st.plotly_chart(fig1, use_container_width=True)

# ── 5 cartes villes en colonnes ─────────────────────────────
cols = st.columns(5)
for i, (ville, row) in enumerate(df_jour.set_index('ville').iterrows()):
    with cols[i]:
        emoji_chaleur = '🔥' if row['temp_max'] > 35 else '☀'
        st.metric(
            label=f'🏙 {ville} {emoji_chaleur}',
            value=f"{row['temp_max']:.1f} °C",
            delta=f"min {row['temp_min']:.1f} °C"
        )
        st.caption(f"💧 Humidité : {row['humidite']}%")
        st.caption(f"🌧 Préc. : {row['precipitations']} mm")

st.divider()
# ── Tableau récapitulatif ────────────────────────────────────
st.subheader('📋 Récapitulatif du jour')
cols_affich = ['ville','temp_max','temp_min','temp_moy','humidite','precipitations','iqa']
st.dataframe(
    df_jour[cols_affich].set_index('ville'),
    use_container_width=True
)

# ── 4ème graphique : scatter temp_max vs humidite color=ville ─
if not df_jour.empty:
    fig4 = px.scatter(
        df_jour,
        x='temp_max',
        y='humidite',
        color='ville',
        size='temp_moy',
        hover_data=['temp_min', 'precipitations'],
        title='Temp max vs Humidité (par ville)',
        labels={'temp_max': 'Température max (°C)', 'humidite': 'Humidité (%)'}
    )
    st.plotly_chart(fig4, use_container_width=True)

# Affiche la ville la plus chaude du jour
if not df_jour.empty:
    city_hottest = df_jour.loc[df_jour['temp_max'].idxmax()]
    st.info(f"☀️ Ville la plus chaude du jour : {city_hottest['ville']} ({city_hottest['temp_max']:.1f} °C)")