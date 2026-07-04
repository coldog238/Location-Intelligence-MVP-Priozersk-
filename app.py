import streamlit as st
import pandas as pd
import numpy as np
import plotly.express as px

st.set_page_config(
    layout='wide',
    page_title="Анализ Приозерска", 
    page_icon="🗺️"   
)
df = pd.read_csv('priozersk_osm_places.csv')



st.sidebar.subheader(
    'Временной промежуток', 
    text_alignment='center',
    divider=True
)
choise = st.sidebar.radio('Категория', ['Зима','Весна', "Лето", "Осень"])

# formule: S = w_tourism * Xtourism + w_amenity * Xamenity + w_road * G
# w_tourism, w_amenity - коэффициенты значимости
# w_road - коэффициент загруженности дорог (Лето - 0.6, Осень/Весна - 0.2, Зима- 0.09)
# G = 100 * e^(-a*d), a - коэф скорости затухания (Ex: 0.7), d - расстояние до вокзала в км

value = st.sidebar.slider(
    label='Коэффициент влияния близости точки к вокзалу',
    min_value=0.1,
    max_value=1.0,
    step=0.01
)
degree = -value * df['Расстояние_до_вокзала_км']
G = np.exp(degree)

if choise == 'Зима':
    w_tourism = 0.1
    w_amenity = 0.9
    w_road = 0.09
if choise == "Весна":
    w_tourism = 0.3
    w_amenity = 0.7
    w_road = 0.2
if choise == "Лето":
    w_tourism = 0.6
    w_amenity = 0.4
    w_road = 0.6
if choise == "Осень":
    w_tourism = 0.4
    w_amenity = 0.6
    w_road = 0.2

df['Потенциал_точки'] = (w_tourism * df['tourism'].notna().astype(int) * 100 +
                          w_amenity * df['amenity'].notna().astype(int) * 100 + 
                          w_road * G * 100)



m1, m2, m3= st.columns(3)
with m1:
    st.metric(label="Всего локаций в анализе", value=f"{len(df)} точек")
with m2:
    st.metric(label="Приоритет сезона", value="Локальный спрос" if w_amenity > w_tourism else "Туристический поток")
with m3:
    st.metric(label="Влияние вокзала", value=f"{int(w_road * 100)}%")


st.header(
    'Анализ общественных мест г.Приозерск на основе геоданных',
    text_alignment='center',
    divider=True
          
)

col1, col2 = st.columns([4, 6], gap='large')

with col1:
    st.subheader("🔝 Топ-10 перспективных локаций")
    top_df = df.sort_values(by='Потенциал_точки', ascending=False).head(10).reset_index(drop=True)
    top_df.index += 1
    st.dataframe(top_df[['name', 'Потенциал_точки']], use_container_width=True)

with col2:
    st.subheader('🗺️ Интерактивная ГИС-карта')
    fig1 = px.density_mapbox(
        data_frame=df,
        lat='lat',
        lon='lon',
        hover_name='name',
        z='Потенциал_точки',
        radius=15,
        color_continuous_scale='Magma',
        zoom=12

    )
    fig1.update_layout(mapbox_style='open-street-map')
    fig1.update_layout(margin=dict(l=0, r=0, t=0, b=0))
    st.plotly_chart(fig1, use_container_width=True)