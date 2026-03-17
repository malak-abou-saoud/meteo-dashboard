import streamlit as st
import pandas as pd
import plotly.express as px
import requests
from datetime import datetime, timedelta
from data import generer_donnees, VILLES
st.set_page_config(
page_title='Météo Maroc Dashboard',
page_icon='🌤',
layout='wide' # ← layout wide = utilise toute la largeur
)
# CSS personnalisé
st.markdown("""
<style>
body { background: #0f172a; color: #e2e8f0; }
.stButton>button { background-color: #f59e0b; color: #111827; }
</style>
""", unsafe_allow_html=True)
# ── Chargement des données ──────────────────────────────────
df = generer_donnees()
# ── En-tête ─────────────────────────────────────────────────
st.title('🌤 Météo Maroc — Tableau de Bord')
st.caption('Données simulées pour 5 villes · Juin 2024')
st.divider()
# ── Sidebar global
st.sidebar.header('🗓 Filtres globaux')
selected_city = st.sidebar.selectbox('Ville (OpenWeatherMap + comparaison)', sorted(df['ville'].unique()), index=0)
api_key = st.sidebar.text_input('OpenWeatherMap API Key (facultatif)')
selected_indicateur = st.sidebar.radio('Indicateur qualité', ['IQA', 'PM2.5', 'PM10'])
dates = sorted(df['date'].unique())
date_choisie = st.sidebar.select_slider(
    'Sélectionner une date',
    options=dates,
    value=dates[0]  # Première date par défaut
)
show_temp_min = st.sidebar.checkbox('Afficher temp. minimales', value=False)
iqa_seuil = st.sidebar.slider('Seuil IQA d\'alerte', min_value=50, max_value=200, value=120)
alert_email = st.sidebar.text_input('Email d\'alerte (simulé)')
# Sauvegarde en session_state pour que les autres pages y accèdent
st.session_state['date_choisie'] = date_choisie
# ── Données du jour sélectionné ─────────────────────────────
df_jour = df[df['date'] == date_choisie]
if api_key:
    lat = VILLES[selected_city]['lat']
    lon = VILLES[selected_city]['lon']
    try:
        res = requests.get(f'https://api.openweathermap.org/data/2.5/weather?lat={lat}&lon={lon}&appid={api_key}&units=metric&lang=fr', timeout=4)
        if res.status_code == 200:
            payload = res.json()
            st.success(f"🌍 {selected_city} temps réel: {payload['weather'][0]['description'].capitalize()}, {payload['main']['temp']:.1f}°C")
        else:
            st.warning(f"API OWM erreur {res.status_code}")
    except Exception as e:
        st.warning(f"API OWM indisponible: {e}")

# prévisions J+5 simples
start = datetime.strptime(date_choisie, '%Y-%m-%d')
forecast = []
base = df_jour[df_jour['ville'] == selected_city]
if not base.empty:
    base_temp = float(base['temp_max'].iloc[0])
    for i in range(1, 6):
        d = (start + timedelta(days=i)).strftime('%Y-%m-%d')
        forecast.append({'date': d, 'temp_max': round(base_temp + i*0.4,1), 'temp_min': round(base_temp - 8 + i*0.2,1)})
    st.subheader('📅 Prévisions simulées J+5')
    st.table(pd.DataFrame(forecast))

st.subheader(f'📅 Conditions du {date_choisie}')
st.subheader('🗺️ Carte interactive des villes')
st.map(df_jour.rename(columns={'latitude': 'lat', 'longitude': 'lon'}), zoom=5)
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
        if row['temp_max'] > 35:
            weather_emoji = '🔥 Chaud'
        elif row['temp_max'] < 20:
            weather_emoji = '❄️ Frais'
        else:
            weather_emoji = '☀️ Modéré'
        st.metric(
            label=f'🏙 {ville} {weather_emoji}',
            value=f"{row['temp_max']:.1f} °C",
            delta=f"min {row['temp_min']:.1f} °C"
        )
        st.caption(f"💧 Humidité : {row['humidite']}%")
        st.caption(f"🌧 Préc. : {row['precipitations']} mm")
        st.caption(f"🌫 IQA : {row['iqa']} ({'🟢' if row['iqa']<=50 else '🟠' if row['iqa']<=100 else '🔴'})")

over_count = (df_jour['iqa'] > iqa_seuil).sum()
if over_count > 3:
    st.warning(f"⚠️ {over_count} villes dépassent le seuil IQA {iqa_seuil}.")
    if alert_email:
        st.info(f"📧 Alerte email envoyé à {alert_email} (simulation)")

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

# Comparaison semaine N vs N-1
st.subheader('🔁 Comparaison semaine N vs semaine N-1 (temp max)')
city_df = df[df['ville'] == selected_city]
selected_dt = datetime.strptime(date_choisie, '%Y-%m-%d')
week_n = city_df[(city_df['date'] >= (selected_dt - timedelta(days=6)).strftime('%Y-%m-%d')) & (city_df['date'] <= date_choisie)]
week_n1 = city_df[(city_df['date'] >= (selected_dt - timedelta(days=13)).strftime('%Y-%m-%d')) & (city_df['date'] < (selected_dt - timedelta(days=6)).strftime('%Y-%m-%d'))]
if not week_n.empty and not week_n1.empty:
    avg_n = week_n['temp_max'].mean()
    avg_n1 = week_n1['temp_max'].mean()
    st.metric('Temp max semaine N', f"{avg_n:.1f}°C", delta=f"{avg_n-avg_n1:+.1f}°C")
else:
    st.info('Pas assez de données pour comparer la semaine N et N-1.')

# Affiche la ville la plus chaude du jour
if not df_jour.empty:
    city_hottest = df_jour.loc[df_jour['temp_max'].idxmax()]
    st.info(f"☀️ Ville la plus chaude du jour : {city_hottest['ville']} ({city_hottest['temp_max']:.1f} °C)")