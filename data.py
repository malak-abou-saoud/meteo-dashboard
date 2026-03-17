import pandas as pd
import random
from datetime import datetime, timedelta
import streamlit as st
# Villes marocaines avec coordonnées approximatives
VILLES = {
'Casablanca': {'lat': 33.5731, 'lon': -7.5898, 'altitude': 56},
'Marrakech': {'lat': 31.6295, 'lon': -7.9811, 'altitude': 466},
'Fès': {'lat': 34.0181, 'lon': -5.0078, 'altitude': 410},
'Tanger': {'lat': 35.7595, 'lon': -5.8340, 'altitude': 15},
'Agadir': {'lat': 30.4278, 'lon': -9.5981, 'altitude': 44},
}
@st.cache_data # Mémorise le résultat — ne recalcule pas à chaque clic
def generer_donnees():
    random.seed(42) # Reproductibilité garantie
    rows = []
    # Génère 30 jours de données pour chaque ville
    for ville, info in VILLES.items():
        # Températures réalistes selon latitude
        base_temp = 28 - (info['lat'] - 30) * 0.8
        for i in range(30):
            date = datetime(2024, 6, 1) + timedelta(days=i)
            temp_max = base_temp + random.uniform(-3, 5)
            temp_min = temp_max - random.uniform(8, 14)
            rows.append({
                'date': date.strftime('%Y-%m-%d'),
                'ville': ville,
                'temp_max': round(temp_max, 1),
                'temp_min': round(temp_min, 1),
                'temp_moy': round((temp_max + temp_min) / 2, 1),
                'humidite': random.randint(30, 85),
                'precipitations': round(random.uniform(0, 8), 1),
                # Indice qualité air (0=bon, 500=dangereux)
                'iqa': random.randint(15, 180),
                'pm25': round(random.uniform(5, 65), 1),
                'pm10': round(random.uniform(10, 120), 1),
                'latitude': info['lat'],
                'longitude': info['lon'],
            })
    return pd.DataFrame(rows)

def categorie_iqa(iqa):
    """Retourne la catégorie et la couleur selon l'indice IQA"""
    if iqa <= 50:
        return 'Bon', '#22C55E'
    if iqa <= 100:
        return 'Modéré', '#EAB308'
    if iqa <= 150:
        return 'Mauvais', '#F97316'
    return 'Très mauvais', '#EF4444'