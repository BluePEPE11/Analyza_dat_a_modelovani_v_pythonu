## Funkce na formátování dat k mapě

def df_format(
    df_reg_gdp, df_zamn, df_vzdel, rok):
    """
    vrací naformátovný df s dopočtenými hodnotami
    """


    # filtrování reg gdp 
    df_reg_gdp = df_reg_gdp[(df_reg_gdp['freq'] == 'A') &
                    (df_reg_gdp['unit'] =='EUR_HAB') 
                    ]

    # filtrování zamn 
    df_zamn = df_zamn[(df_zamn['freq'] == 'A') &
                    (df_zamn['unit'] =='PC') &
                    (df_zamn['sex'] == 'T') &
                    (df_zamn['age'] == 'Y_GE15')
                    ]

    # filtrování vzdel
    df_vzdel = df_vzdel[(df_vzdel['freq'] == 'A') &
                        (df_vzdel['sex'] =='T') &
                        (df_vzdel['isced11'] == 'ED5-8') &
                        (df_vzdel['age'] == 'Y25-64') & 
                        (df_vzdel['unit'] == 'PC')
                    ]


    # rok který cheme 
    df_reg_gdp_vyuzi = df_reg_gdp[['geo\\TIME_PERIOD', rok]]
    df_zamn_vyuzi = df_zamn[['geo\\TIME_PERIOD', rok]]
    df_vzdel_vyuzi = df_vzdel[['geo\\TIME_PERIOD', rok]]

    # přejmenovat - abych neměl několik stejně pojmenovaných sloupců 
    df_reg_gdp_vyuzi = df_reg_gdp_vyuzi.rename(columns={rok: 'reg_gdp'})
    df_zamn_vyuzi = df_zamn_vyuzi.rename(columns={rok: 'zamn'})
    df_vzdel_vyuzi = df_vzdel_vyuzi.rename(columns={rok: 'vzdel'})

    # sloučím na jeden df
    df = df_reg_gdp_vyuzi.merge(df_zamn_vyuzi, on='geo\\TIME_PERIOD', how='left') \
                    .merge(df_vzdel_vyuzi, on='geo\\TIME_PERIOD', how='left')

    # průměry pro 
    prumer_reg_gdp = df["reg_gdp"].mean()
    prumer_zamn = df["zamn"].mean()
    prumer_vzdel = df["vzdel"].mean()

    # smd odcyhlka 
    smd_odchylka_reg_gdp = df["reg_gdp"].std()
    smd_odchylka_zamn = df["zamn"].std()
    smd_odchylka_vzdel = df["vzdel"].std()

    # z-skóre 
    df["reg_gdp_z"] = (df["reg_gdp"] - prumer_reg_gdp) / smd_odchylka_reg_gdp 
    df["zamn_z"] = (df["zamn"] - prumer_zamn) / smd_odchylka_zamn 
    df["vzdel_z"] = (df["vzdel"] - prumer_vzdel) / smd_odchylka_vzdel 
    return df 

## Funkce na formátování dat pro časové řady

def format_zamn(df_zamn):

    # filtrování zamn 
    zamn_df = df_zamn[(df_zamn['freq'] == 'A') &
                      (df_zamn['unit'] =='PC') &
                      (df_zamn['sex'] == 'T') &
                      (df_zamn['age'] == 'Y_GE15')
                    ]

    # Úprava zaměstnanosti na klasické ČŘ
    zamn_df = zamn_df.drop(["freq", "unit", "sex", "age"], axis=1)
    zamn_df.rename(columns={"geo\TIME_PERIOD": "geo"}, inplace=True)
    zamn_df = zamn_df.set_index("geo")
    
    return zamn_df

def format_vzdel(df_vzdel):

    # filtrování vzdel
    vzdel_df = df_vzdel[(df_vzdel['freq'] == 'A') &
                        (df_vzdel['sex'] =='T') &
                        (df_vzdel['isced11'] == 'ED5-8') &
                        (df_vzdel['age'] == 'Y25-64') & 
                        (df_vzdel['unit'] == 'PC')
                    ]

    # Úprava vzdělání na klasické ČŘ
    vzdel_df = vzdel_df.drop(["freq", "sex", "age", "isced11", "unit"], axis=1)
    vzdel_df.rename(columns={"geo\TIME_PERIOD": "geo"}, inplace=True)
    vzdel_df = vzdel_df.set_index("geo")
    
    return vzdel_df

def format_gdp(df_reg_gdp):

    # filtrování gdp 
    gdp_df = df_reg_gdp[(df_reg_gdp['freq'] == 'A') &
                    (df_reg_gdp['unit'] =='EUR_HAB') 
                    ]

    # Úprava gdp na klasické ČŘ
    gdp_df = gdp_df.drop(["freq", "unit"], axis=1)
    gdp_df.rename(columns={"geo\TIME_PERIOD": "geo"}, inplace=True)
    gdp_df = gdp_df.set_index("geo")
    
    return gdp_df

## Tvorba grafů pro časové řady

def graf_celk(vyber_regionu, data_graf, ukazatel, porovnani):

    import matplotlib.pyplot as plt

    #výběr dat pro graf
    if ukazatel == "zamn":
        titulek = f"Vývoj zaměstnanosti v regionu {vyber_regionu}"
        y_label = "Zaměstnanost (%)"
    elif ukazatel == "vzdel":
        titulek = f"Vývoj podílu vysokoškolsky vzdělaných v regionu {vyber_regionu} (ISCED 5-8)"
        y_label = "Podíl (%)"
    else:
        titulek = f"Vývoj HDP na obyvatele v regionu {vyber_regionu}"
        y_label = "HDP (EUR per capita)"

    # výběr regionu pro porovnání
    if porovnani == "EU":
        data_graf_reg = data_graf[data_graf.index.str.startswith(vyber_regionu, na=False) | (data_graf.index =="EU27_2020")]
    else:
        data_graf_reg = data_graf[data_graf.index.str.startswith(vyber_regionu, na=False) | (data_graf.index == vyber_regionu[:2])]

    roky = [col for col in data_graf_reg.columns if col.isdigit()]
    roky = [r for r in roky if int(r) >= 2005]  # Filtrujeme roky od 2005
  
    # Vykreslení
    plt.style.use("seaborn-v0_8-whitegrid")
    fig_cr, ax = plt.subplots(figsize=(10, 5))
  
    for idx, row in data_graf_reg.iterrows():
        kod_regionu = row.name
        hodnoty = row[roky].astype(float)
        ax.plot(roky, hodnoty, marker='o', label=kod_regionu)
  
    ax.set_title(titulek, fontsize=14)
    ax.set_xlabel("Rok", fontsize=12)
    ax.set_ylabel(y_label, fontsize=12)
    ax.legend(title="Region", loc="upper left", bbox_to_anchor=(1.01, 1))
    plt.xticks(rotation=45)
    plt.tight_layout()
  
    ax.tick_params(axis='x', rotation=45)
    fig_cr.tight_layout()
  
    return fig_cr