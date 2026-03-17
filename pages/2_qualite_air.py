import streamlit as st
import plotly.express as px
import pandas as pd
from data import generer_donnees, categorie_iqa


st.set_page_config(page_title='Qualité Air', page_icon='��', layout='wide')


df = generer_donnees()


st.title('�� Qualité de l\'Air')
st.divider()


# ── Récupérer la date depuis session_state si disponible ─────
# L'utilisateur a peut-être sélectionné une date sur l'accueil
date_defaut = df['date'].max()
if 'date_choisie' in st.session_state:
 date_defaut = st.session_state['date_choisie']


# ── Sidebar ─────────────────────────────────────────────────
st.sidebar.header('🌤 Filtres')

dates = sorted(df['date'].unique())
date_sel = st.sidebar.selectbox(
    'Date',
    options=dates,
    index=dates.index(date_defaut)
)

indic_choice = st.sidebar.radio(
    'Indicateur',
    options=['IQA', 'PM2.5', 'PM10'],
    index=0
)

seuil_alerte = st.sidebar.slider(
    'Seuil d\'alerte IQA',
    min_value=50,
    max_value=200,
    value=100,
    help='Les villes au-dessus de ce seuil sont surlignées en rouge'
)

# ── Données du jour ──────────────────────────────────────────
df_jour = df[df['date'] == date_sel]


# ── Tableau de bord IQA par ville ───────────────────────────
st.subheader(f'�� Indice de Qualité de l\'Air — {date_sel}')

cols = st.columns(5)
for i, row in df_jour.iterrows():
    ville = row['ville']
    iqa = row['iqa']
    cat, couleur = categorie_iqa(iqa)
    col_idx = list(df_jour['ville']).index(ville)

    with cols[col_idx % 5]:
        # Alerte si au-dessus du seuil
        if iqa > seuil_alerte:
            st.error(f'⚠ {ville}')
        else:
            st.success(f'✓ {ville}')

        st.metric('IQA', iqa, delta=None)
        st.caption(f'Catégorie : **{cat}**')
        st.caption(f'PM2.5 : {row["pm25"]} µg/m³')
        st.caption(f'PM10 : {row["pm10"]} µg/m³')


# Alerte générale
villes_au_dessus = (df_jour['iqa'] > seuil_alerte).sum()
if villes_au_dessus > 3:
    st.warning(f'⚠️ Plus de {villes_au_dessus} villes dépassent le seuil d\'alerte ({seuil_alerte})')

st.divider()

# ── Graphique évolution indicateur ───────────────────────────
indicateur_col = 'iqa' if indic_choice == 'IQA' else ('pm25' if indic_choice == 'PM2.5' else 'pm10')
st.subheader(f'📈 Évolution de {indic_choice} sur 30 jours')

fig = px.line(
    df,
    x='date',
    y=indicateur_col,
    color='ville',
    title=f'Indice {indic_choice} — Toutes villes',
    labels={indicateur_col: indic_choice, 'date': 'Date'}
)
# Ajouter la ligne de seuil (seuil IQA seulement)
fig.add_hline(
    y=seuil_alerte,
    line_dash='dash',
    line_color='red',
    annotation_text=f'Seuil alerte ({seuil_alerte})',
)
st.plotly_chart(fig, use_container_width=True)


# ── Tableau de synthèse ──────────────────────────────────────
st.divider()
col1, col2 = st.columns([2, 1]) # Colonnes de largeurs inégales


with col1:
 st.subheader('�� Données complètes')
 st.dataframe(
 df_jour[['ville','iqa','pm25','pm10','humidite']].set_index('ville'),
 use_container_width=True
 )


with col2:
    st.subheader('🧭 Répartition par catégorie')
    # Ajouter colonne catégorie
    df_jour = df_jour.copy()
    df_jour['categorie'] = df_jour['iqa'].apply(lambda x: categorie_iqa(x)[0])
    fig_bar = px.bar(
        df_jour,
        x=indicateur_col,
        y='ville',
        orientation='h',
        color='categorie',
        title=f'Répartition {indic_choice} par catégorie',
        labels={
            'ville': 'Ville',
            indicateur_col: indic_choice,
            'categorie': 'Catégorie'
        }
    )
    st.plotly_chart(fig_bar, use_container_width=True)
