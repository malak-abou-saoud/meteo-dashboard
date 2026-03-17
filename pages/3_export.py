import streamlit as st
import pandas as pd
from data import generer_donnees


st.set_page_config(page_title='Export', page_icon='��', layout='wide')


df = generer_donnees()


st.title('�� Export des Données')
st.caption('Choisissez les données à télécharger en CSV')
st.divider()


# ── Options de filtrage ──────────────────────────────────────
col1, col2, col3 = st.columns(3)


with col1:
 villes_sel = st.multiselect(
 '�� Villes',
 options=sorted(df['ville'].unique()),
 default=sorted(df['ville'].unique())
 )


with col2:
 dates = sorted(df['date'].unique())
 date_debut = st.selectbox('�� Date début', dates, index=0)


with col3:
 date_fin = st.selectbox('�� Date fin', dates, index=len(dates)-1)


# ── Colonnes à inclure ───────────────────────────────────────
st.subheader('Colonnes à inclure dans l\'export')
toutes_cols = ['date','ville','temp_max','temp_min','temp_moy',

 'humidite','precipitations','iqa','pm25','pm10']


cols_sel = st.multiselect(
 'Sélectionner les colonnes',
 options=toutes_cols,
 default=toutes_cols
)

# ── Aperçu des données filtrées ──────────────────────────────
df_export = df[
 df['ville'].isin(villes_sel) &
 (df['date'] >= date_debut) &
 (df['date'] <= date_fin)
]


if cols_sel:
 df_export = df_export[cols_sel]


st.divider()
st.subheader(f'Aperçu — {len(df_export)} lignes sélectionnées')
st.dataframe(df_export, use_container_width=True)


# ── Boutons de téléchargement ────────────────────────────────
st.divider()
col_dl1, col_dl2, col_dl3 = st.columns(3)


with col_dl1:
 # Téléchargement CSV
 csv = df_export.to_csv(index=False).encode('utf-8')
 st.download_button(

 label='⬇ Télécharger CSV',
 data=csv,
 file_name='meteo_maroc.csv',
 mime='text/csv',
 use_container_width=True
 )


with col_dl2:
 # Statistiques globales
 stats = df_export.describe().round(1)
 csv_stats = stats.to_csv().encode('utf-8')
 st.download_button(
 label='⬇ Télécharger Statistiques',
 data=csv_stats,
 file_name='meteo_statistiques.csv',
 mime='text/csv',
 use_container_width=True
 )


with col_dl3:
 # Résumé par ville
 if 'temp_max' in df_export.columns and 'ville' in df_export.columns:
 resume = df_export.groupby('ville')['temp_max'].agg(
 Moyenne='mean', Max='max', Min='min'
 ).round(1)
 csv_resume = resume.to_csv().encode('utf-8')
 st.download_button(
 label='⬇ Télécharger Résumé villes',
 data=csv_resume,

 file_name='meteo_resume_villes.csv',

 mime='text/csv',
 use_container_width=True
 )
 else:
 st.info('Sélectionnez les colonnes ville et temp_max pour ce résumé.')

