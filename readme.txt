================================================================================
EVROPSKÉ STATISTIKY – INTERAKTIVNÍ DASHBOARD REGIONŮ NUTS 2
================================================================================

Interaktivní webová aplikace v knihovně Streamlit, která slouží 
k analýze a vizualizaci vybraných socioekonomických ukazatelů v regionech 
Evropské unie na úrovni NUTS 2 v letech 2015–2024 (s časovými 
řadami od roku 2005).

Aplikace stahuje aktuální statistiky přímo z databáze Eurostat, mapové 
podklady načítá online ze serveru GISCO a umožňuje uživatelům hledat regiony, 
které se nejvíce blíží zadanému ekonomicko-sociálnímu profilu, pomocí výpočtu 
vícerozměrné euklidovské vzdálenosti.

--------------------------------------------------------------------------------
1. HLAVNÍ FUNKCE APLIKACE
--------------------------------------------------------------------------------
* Výběr sledovaného roku: 
  Posuvník pro filtrování dat v mapě v rozmezí let 2015–2024.

* Vyhledávání podobných regionů (standardizovaná vzdálenost): 
  Uživatel si pomocí posuvníků nastaví cílové hodnoty regionálního HDP, 
  zaměstnanosti a vzdělání. Aplikace hodnoty standardizuje (z-skóre) a pro každý region 
  vypočítá euklidovskou vzdálenost.

* Interaktivní kartogram: 
  Mapa regionů NUTS 2 (bez zámořských území FRY1–5, ES70, PT20, PT30) 
  vykreslená přes knihovnu Plotly, kde barevná škála vyjadřuje míru podobnosti regionu 
  se zvoleným profilem.

* Přehled metrik vybraného regionu: 
  Po kliknutí na libovolný region v mapě se pomocí karet (st.metric) zobrazí 
  jeho NUTS 2 kód, anglický název a přesné hodnoty regionálního HDP, 
  zaměstnanosti a podílu vysokoškolsky vzdělaných včetně odchylky 
  oproti průměru sledovaných regionů.

* Grafy časových řad (od roku 2005): 
  Pro vybraný region lze vykreslit historický vývoj jednotlivých ukazatelů 
  a porovnat jej vůči průměru dané země nebo celé EU (EU27_2020).

* Cachování dat: 
  Načítání dat z Eurostatu i mapových podkladů 
  je cachováno na jednu hodinu pro rychlou odezvu aplikace.

--------------------------------------------------------------------------------
2. DATOVÉ ZDROJE A METODIKA FILTROVÁNÍ
--------------------------------------------------------------------------------
Aplikace využívá veřejné datové sady Eurostatu (roční frekvence freq='A') 
a geografické podklady GISCO:

* nama_10r_2gdp (Regionální HDP):
  - HDP na obyvatele v EUR (unit='EUR_HAB').

* lfst_r_lfe2emprt (Míra zaměstnanosti):
  - Procento zaměstnaných (unit='PC'), celková populace (sex='T'), 
    věková kategorie 15 let a více (age='Y_GE15').

* edat_lfse_04 (Vysokoškolské vzdělání):
  - Podíl obyvatel v % (unit='PC') s terciárním vzděláním (isced11='ED5-8'), 
    celková populace (sex='T') ve věku 25–64 let (age='Y25-64').

* GISCO GeoJSON (NUTS_RG_20M_2024_4326.geojson):
  - Geografické hranice regionů NUTS (verze 2024, měřítko 1:20M, EPSG:4326) 
    načítané přímo z oficiálního serveru Evropské komise a filtrované na 
    úroveň LEVL_CODE == 2.

--------------------------------------------------------------------------------
3. STRUKTURA PROJEKTU A POPIS MODULŮ
--------------------------------------------------------------------------------
├── main.py             # Hlavní soubor Streamlit aplikace (UI, mapa, metriky)
├── funkce.py           # Pomocný modul pro zpracování dat a tvorbu grafů
├── requirements.txt    # Seznam požadovaných Python knihoven
└── README.txt          # Dokumentace projektu

Přehled funkcí v modulu funkce.py:
* df_format(df_reg_gdp, df_zamn, df_vzdel, rok)
  Filtruje surová data z Eurostatu pro zvolený rok, sloučí je do jedné tabulky 
  podle kódu regionu a vypočítá standardizované hodnoty (z-skóre) pro všechny 
  tři ukazatele.
* format_zamn(df_zamn), format_vzdel(df_vzdel), format_gdp(df_reg_gdp)
  Připravují matice časových řad (indexované podle kódu 'geo') pro vykreslování 
  historického vývoje ukazatelů.
* graf_celk(vyber_regionu, data_graf, ukazatel, porovnani)
  Generuje graf časové řady v knihovně Matplotlib (od roku 2005) pro vybraný 
  region a jeho podúrovně v porovnání s národním průměrem ('region') nebo 
  průměrem EU ('EU27_2020').

--------------------------------------------------------------------------------
4. INSTALACE A LOKÁLNÍ SPUŠTĚNÍ
--------------------------------------------------------------------------------
1) Požadavky:
   - Python 3.9 nebo novější
   - Aktivní připojení k internetu (pro stahování dat z Eurostatu a mapy z GISCO)

2) Instalace závislostí:
   Je nutná instalace knihoven ze souboru requirements.txt:

   pip install -r requirements.txt

3) Spuštění aplikace:
   V terminálu v kořenové složce projektu spusťte:

   python -m streamlit run main.py

   Aplikace se následně automaticky otevře v prohlížeči na adrese:
   http://localhost:8501
