import pandas as pd 
import eurostat
import geopandas as gpd
import matplotlib.pyplot as plt

import streamlit as st
from streamlit_folium import st_folium 
import mapclassify

from shapely.geometry import Point
import mplcursors

import plotly.express as px
from streamlit_plotly_events import plotly_events

import os
# os.chdir(r"C:\Users\lukas\OneDrive\Plocha\Data_analysiss_projekt")
# Vlastní fce 
from funkce import df_format
from funkce import format_zamn
from funkce import format_vzdel
from funkce import format_gdp
from funkce import graf_celk

# kód 
# reg gdp 
kod_regGDP = 'nama_10r_2gdp'
# kompensace zamestnancu 
kod_comp = 'nama_10r_2coe'
# nezamestnanost 
kod_zamn = 'lfst_r_lfe2emprt'
# vzdelani 
kod_vzdel = 'edat_lfse_04'

# data 
# ! streamlit proběhne kód při každé změně, není vhodné načítat pokaždé data z eurostatu
@st.cache_data(ttl=3600) # do cache na hodinu 
def load_reg():
    return eurostat.get_data_df(kod_regGDP) #<============== KOMP NA RGDP NA TEST 
df_reg_gdp = load_reg()

@st.cache_data(ttl=3600) # do cache na hodinu 
def load_zamn():
    return eurostat.get_data_df(kod_zamn)  
df_zamn = load_zamn()

@st.cache_data(ttl=3600) # do cache na hodinu 
def load_vzdel():
    return eurostat.get_data_df(kod_vzdel)  
df_vzdel = load_vzdel()


# Titulek Dashboardu
st.title(f"Evropské statistiky")
rok = st.slider(
    "Rok",
    min_value= 2015,
    max_value= 2024,
    value= 2024
)
rok = str(rok)
# naformátování dat a výpočet 

df = df_format(df_reg_gdp = df_reg_gdp, df_zamn=df_zamn, df_vzdel= df_vzdel, rok = rok)

# průměry pro 
prumer_reg_gdp = df["reg_gdp"].mean()
prumer_zamn = df["zamn"].mean()
prumer_vzdel = df["vzdel"].mean()

# smd odcyhlka 
smd_odchylka_reg_gdp = df["reg_gdp"].std()
smd_odchylka_zamn = df["zamn"].std()
smd_odchylka_vzdel = df["vzdel"].std()

selected_row = None

### Úprava dat pro grafy - zpracování dat
zamn_df = format_zamn(df_zamn)
vzdel_df = format_vzdel(df_vzdel)
gdp_df = format_gdp(df_reg_gdp)

# # # # # # # # Clanker - Dashboard # # # # # # # # # # # # # # # # # # # # # # # # # # # # # # # # # # # # # # # # 

# promn reg_gdp zamn vzdel # # # # # # # # # # # # # # # # # # # # # # # # # # # # # # # # # # # # # # # # # # # # # # 

# slidery
Reg_GDP = st.slider(
    "Regionalní HDP",
    min_value= df["reg_gdp"].min(),
    max_value= df["reg_gdp"].max(),
    value= prumer_reg_gdp
)
std_reg_gdp = (Reg_GDP - prumer_reg_gdp) / smd_odchylka_reg_gdp

nezamn = st.slider(
    "Zaměstnanost",
    min_value= df["zamn"].min(),
    max_value= df["zamn"].max(),
    value= prumer_zamn
)
std_nezamn = (nezamn - prumer_zamn) / smd_odchylka_zamn

vzdel = st.slider(
    "Vzdělání",
    min_value= df["vzdel"].min(),
    max_value= df["vzdel"].max(),
    value= prumer_vzdel
)
std_vzdel = (vzdel - prumer_vzdel) / smd_odchylka_vzdel

# # # # # # # # # # # # # # # # # # # # # # # # # # # # # # # # # # # # # # # # # # # # # # # # # # # # # # # # # # # # 

# vzdálenosti od zvoleného bodu 

df["d"] = ( 
    (df["reg_gdp_z"] - std_reg_gdp)**2 + 
    (df["zamn_z"] - std_nezamn)**2 + 
    (df["vzdel_z"] - std_vzdel)**2
)**0.5

# # # # # # # # # # # # # # # # # # # # # # # # # # # # # # # # # # # # # # # # # # # # # # # # # # # # # # # # # # # # 

# vykreslení - vyblil clanker 

# NUTS kódy

# stejný jako data z eurostat - ať se opakovaně nanačítá 
@st.cache_data
def regiony():
    cesta = "https://gisco-services.ec.europa.eu/distribution/v2/nuts/geojson/NUTS_RG_20M_2024_4326.geojson"
    x = gpd.read_file(cesta)
    x = x[x['LEVL_CODE'] == 2]
    x = x[~x['NUTS_ID'].isin(['FRY1', 'FRY2', 'FRY3','FRY4', 'FRY5','ES70', 'PT20', 'PT30'])] # zlikvidování "overseas territories"
    return x
gdf = regiony()


# left join dat na NUTS kódy
gdf = gdf.merge(
    df,
    left_on='NUTS_ID',
    right_on='geo\\TIME_PERIOD',
    how='left'
)

# plot 
fig = px.choropleth(
    gdf,
    geojson=gdf.geometry,
    locations=gdf.index,
    color='d',
    hover_name='NUTS_ID',
    color_continuous_scale='YlGnBu',
    range_color=(0, 7)
)

fig.update_geos(
    fitbounds="locations",
    visible=False
)

fig.update_layout(
    title="",
    height=700,
    margin={"r": 0, "t": 50, "l": 0, "b": 0}
)

# Display map and capture clicks
event = st.plotly_chart(
    fig,
    key="nuts_map",
    on_select="rerun",
    selection_mode="points"
)

# Display selected region
if event and event.selection.points:

    index = event.selection.points[0]["point_index"]
    row = gdf.iloc[index]

    st.subheader("Vybraný region")

    col1, col2col3, col4, col5 = st.columns(2)

    col1.metric(
        label="NUTS2 kód", value=row['NUTS_ID']
    )

    col2.metric(
            label="Název regionu", value=row['NAME_ENGL']
        )

    col3, col4, col5 = st.columns(3)
    
    col3.metric(
            label="Regionální HDP", value = row['reg_gdp'], delta = round( row['reg_gdp'] - prumer_reg_gdp, ndigits= 0 )
        )
    
    col4.metric(
                label="Zaměstnanost", value = row['zamn'], delta = round( row['zamn'] - prumer_zamn, ndigits= 2 )
            )
    col5.metric(
                label="VS vzdělaní", value = row['vzdel'], delta = round(row['vzdel'] - prumer_vzdel, ndigits= 2 )
            )

    st.subheader("Grafy časových řad")

    porovnani = st.radio(
        "Vyberte s čím chcete vybraný region porovnávat:",
        ["***Země***", "***EU***"],
        captions = [
            "Porovnání s průměrem země",
            "Porovnání s průměrem EU"
            ],
    )

    if porovnani == "***Země***":
        porovnani = "region"
    else:
        porovnani = "EU"

    st.divider(gap="xsmall")
    
    col1, col2, col3 = st.columns(3)
    with col1:
        tl_zam = st.button("Zobrazit graf zaměstnanosti")
    with col2:
        tl_vzdel = st.button("Zobrazit graf vzdělání")
    with col3:
        tl_gdp = st.button("Zobrazit graf HDP na obyvatele")
    
    if tl_zam:
        fig_zam = graf_celk(row['NUTS_ID'], zamn_df, "zamn", porovnani)
        st.pyplot(fig_zam)
    if tl_vzdel:
        fig_vzdel = graf_celk(row['NUTS_ID'], vzdel_df, "vzdel", porovnani)
        st.pyplot(fig_vzdel)
    if tl_gdp:
        fig_gdp = graf_celk(row['NUTS_ID'], gdp_df, "gdp", porovnani)
        st.pyplot(fig_gdp)
# spustit
# cd "C:\Users\lukas\OneDrive\Plocha\Data_analysiss_projekt"
# python -m streamlit run main.py
