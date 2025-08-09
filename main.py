import streamlit as st
import polars as pl
import altair as alt

st.set_page_config(page_title="Olimpiadi", page_icon="Olimpiade.png", layout="wide")
st.title(":red[ANALISI DELL'ANDAMENTO OLIMPICO E IL LEGAME CON FATTORI ECONOMICI E DEMOGRAFICI]")
st.header("***:orange[Top 10 del medagliere olimpico per edizione]***")

### Dataset "Country_Medals.csv"
## Preprocessing
# Creiamo il dataset "df_olimpiadi" e lo sistemiamo
df_olimpiadi = (
    # Leggo il file csv
    pl.read_csv("Country_Medals.csv")   # Leggiamo il file .csv
    .rename({"Country_Name": "Country Name"})   # Rinomiamo per semplicità la colonna "Country_Name" in "Country Name"
    #.drop("Country_Code", "Host_city", "Host_country")  # Eliminiamo le colonne che non ci servono
    .sort(pl.col("Year"))   # Riordiniamo il dataset per anno, in ordine crescente 
    # Creiamo 4 nuove colonne: - "Total Medals" calcola il conteggio delle medaglie di ogni nazione, per ogni edizione
    #                          - "Gold Score" serve per la visualizzazione grafica del punteggio degli ori
    #                          - "Silver Score" serve per la visualizzazione grafica del punteggio degli argenti
    #                          - "Medals Score" calcola il punteggio totale delle medaglie di ogni nazione, per ogni edizione

    .with_columns((pl.col("Gold") + pl.col("Silver") + pl.col("Bronze")).alias("Total Medals"),
                  (3*pl.col("Gold")).alias("Gold Score"),
                  (2*pl.col("Silver")).alias("Silver Score"),
                  (3*pl.col("Gold") + 2*pl.col("Silver") + pl.col("Bronze")).alias("Medals Score"),
                  
                  # Per semplicità e necessità, rinomianiamo certe nazioni con il nome attuale
                  (pl.col("Country Name").replace(("Republic of China", "Soviet Union", "ROC", "Unified Team", "United Team of Germany"),
                                                  ("China", "Russia", "Russia", "Russia", "Germany")))
    )
)

# Creiamo una nuova colonna che mi calcola il totale di tutte le medaglie vinte in ogni edizione
df_olimpiadi = df_olimpiadi.join(
    df_olimpiadi.group_by("Year")   # Raggruppiamo le edizioni
          .agg( # Per ogni edizione, sommiamo il conteggio totale di medaglie vinte da ogni nazione
              pl.col("Total Medals").sum().alias("Total Medals per Year")   # Rinominiamo la nuova colonna
            ),
    on="Year"
).with_columns( # Creiamo una nuova colonna che mi calcola la percentuale di medaglie vinte da un paese in ogni edizione
    ((pl.col("Total Medals") / pl.col("Total Medals per Year"))*100).round(2).alias("Perc Medals Share")    # Rinominiamo la nuova colonna
)

## Slider anni
anni = df_olimpiadi.select("Year").unique().sort("Year").to_series().to_list() # Trasformiamo la colonna "Year" in una lista (senza doppioni)
anno_selez = st.slider("**:grey[Seleziona anno]**", min_value=min(anni), max_value=max(anni), step=4)  # Creiamo uno slider con step di 4

# Aggiungiamo un "if" per le edizioni non disputate
edizioni_non_disputate = [1916, 1940, 1944] # Creiamo una lista con gli anni delle edizioni non disputate
if anno_selez in edizioni_non_disputate:    # Se viene selezionato un anno tra 1914, 1940 e 1944
    if anno_selez == edizioni_non_disputate[0]: # Se viene selezionato il 1914
        st.warning("Edizione non disputata causa Prima Guerra Mondiale")    # Stampiamo il warning relativo alla Prima Guerra Mondiale
    else:   # Altrimenti se viengono selezionati gli anni 1940 o 1944
        st.warning("Edizione non disputata causa Seconda Guerra Mondiale")  # Stampiamo il warning relativo alla Seconda Guerra Mondiale
else:   # Se non viene selezionato un anno appartenente alla lista delle edizioni non disputate, stampiamo a video i relativi grafici 
    anno_filt = (df_olimpiadi.  # Prendiamo i primi 10 paesi per numero totale di medaglie vinte
                 filter(pl.col("Year") == anno_selez)   # Selezioniamo la colonna "Year"
                 .sort("Total Medals", descending=True) # Riordiniamo il dataset in ordine di medaglie totali decrescenti (il dataset originale era ordinato per valore delle medaglie)
                 .head(10)  # Prendiamo i primi 10 paesi
                 )
                 
    ### Grafico 1
    ## Top 10 dei paesei per numero totale di medaglie vinte ad ogni edizione
    # Creiamo la "base" del grafico, ovvero, un grafico a barre orizzontali
    base = alt.Chart(anno_filt).mark_bar().encode(
        x=alt.X("Total Medals", title="Numero medaglie"),   # Mettiamo sull'asse X il numero delle medaglie vinte
        y=alt.Y("Country Name", sort="-x", title="Paese"),  # Mettiamo sull'asse Y i paesi
        color=alt.Color("Country Name", legend=None),  # Coloriamo le barre a seconda del paese e togliamo la legenda 
        tooltip=(alt.Tooltip("Total Medals", title="Medaglie vinte:"),  # Configuriamo il tooltip (box che esce al passaggio del mouse sopra una barra del grafico)
                alt.Tooltip("Gold", title="Ori:"),
                alt.Tooltip("Silver", title="Argenti:"),
                alt.Tooltip("Bronze", title="Bronzi:"))
    ).properties(
        title=alt.Title(f"Numero totale di medaglie vinte - Anno: {anno_selez}",   # Inseriamo il titolo che cambia in base all'anno selezionato
        fontSize=18
        ),
        height=450,
        width=500
    )

    # Creiamo le etichette
    text = alt.Chart(anno_filt).mark_text(
        align="left",   # Allineiamo il testo a sinistra
        dx=5,   # Distanza orizzontale dall'ultimo punto
        size=15,    # Grandezza etichette
        tooltip=None    # Rimuoviamo il tooltip per le etichette
    ).encode(   # Codifichiamo le etichette come il grafico
        x="Total Medals",
        y=alt.Y("Country Name", sort="-x"),
        text="Total Medals",
        color="Country Name"
    )

    # Creiamo il grafico finale sovrapponendo la base e le etichette
    chart = base + text

    ### Grafico 2
    ## Punteggio totale di medaglie vinte
    # (Per spiegazione codice vedi "Grafico 1")
    base = alt.Chart(anno_filt).mark_bar().encode(
        x=alt.X("Medals Score", title="Punteggio medaglie"),
        y=alt.Y("Country Name", sort="-x", title="Paese"),
        color=alt.Color("Country Name", title="Nazione", legend=None),
        tooltip=(alt.Tooltip("Medals Score", title="Totale Punteggio:"),
                alt.Tooltip("Gold Score", title="Punteggio Ori:"),
                alt.Tooltip("Silver Score", title="Punteggio Argenti:"),
                alt.Tooltip("Bronze", title="Punteggio Bronzi:"))
    ).properties(
        title = alt.Title(  # Configuriamo il titolo
            text=f"Punteggio totale di medaglie vinte - Anno: {anno_selez}",    # Creiamo il titolo
            fontSize=18,
            subtitle="Punteggio: Oro - 3pt; Argento - 2pt; Bronzo - 1pt", # Creiamo il sottotitolo
            subtitleColor="gray",   # Colore sottotitolo
            subtitleFontStyle="italic"  # Stile sottotitolo
        ),
        height=450,
        width=500
    )
    text = alt.Chart(anno_filt).mark_text(
        align="left",
        dx=5,
        size=15,
        tooltip=None
    ).encode(
        x="Medals Score",
        y=alt.Y("Country Name", sort="-x", title="Paese"),
        text="Medals Score",
        color="Country Name"
    )
    chart2 = base + text
    chart | chart2

    ### Grafico 3
    ## Dominazione (% di medaglie guadagnate sul totale)
    # Creiamo delle colonne che serviranno per la personalizzazione delle etichette
    anno_filt = anno_filt.with_columns(
    (pl.col("Country Name") + "\n" + pl.col("Perc Medals Share").cast(pl.Utf8) + "%").alias("Etichetta")    # Etichetta formato "(paese) (%)"
    ).with_columns(
        (pl.col("Perc Medals Share").cast(pl.Utf8) + "%").alias("Etichetta2")   # Etichetta per il tooltip, formato (valore) + %
    )

    # Creiamo la base del grafico a torta
    base = alt.Chart(anno_filt).mark_arc(outerRadius=120).encode(
        alt.Theta("Perc Medals Share").stack(True),
        alt.Color("Country Name").legend(None),
        tooltip=(alt.Tooltip("Country Name", title="Nazione:"),
                 alt.Tooltip("Etichetta2", title="(%) di medaglie sul totale:") # Inseriamo l'etichetta nel tooltip
        )
    )

    # Creiamo le etichette
    text = base.mark_text(
        lineBreak="\n", # Usiamo "lineBreak" per forzare a capo la stringa quando trova "\n"
        radius=155, # Posizione etichetta
        size=13,    # Grandezza etichetta
        tooltip=None
    ).encode(
        text="Etichetta"    # Stampiamo a schermo l'etichetta
    )
    # Sovrapponiamo la base e le etichette
    chart3 = base + text
    st.markdown(f"**Distribuzione percentuale delle medaglie - Anno: {anno_selez}**")   # Inseriamo il titolo
    chart3

#######################################################################################################################################
### Focus su USA, Cina, Italia, Australia, Brasile e Kenya
st.header("***:orange[Focus su USA, Cina, Italia, Australia, Brasile e Kenya]***")

## Filtriamo le 6 nazioni d'interesse
nazioni = ["Italy", "United States", "Brazil", "Kenya", "Australia", "China"]   # Creiamo una lista con i nomi delle nazioni che ci interessano
naz_selez = st.multiselect(
    "Seleziona i paesi da visualizzare",
    options=nazioni,
    default=nazioni
)
# Creiamo un nuovo dataset "df_filtered" contenente solo i valori delle nazioni scelte
df_filtered = df_olimpiadi.filter(pl.col("Country Name").is_in(naz_selez))

### Grafico 4
## Serie storica del punteggio totale di medaglie vinte (punti: oro - 3, argento - 2, bronzo - 1)
# Creiamo la base del grafico
# (Per la spiegazione della prima parte del codice del grafico vedi "Grafico 1")
base = alt.Chart(df_filtered).mark_line(point=True).encode(
    x=alt.X("Year", title="Anno"),
    y=alt.Y("Perc Medals Share", title="Punteggio totale di medaglie vinte"),
    text="Country Name",
    color=alt.Color("Country Name", title="Nazione"),
    tooltip=(alt.Tooltip("Country Name", title="Paese:"),
             alt.Tooltip("Year", title="Anno:"),
             alt.Tooltip("Perc Medals Share", title="Punteggio Totale:"),
             alt.Tooltip("Gold Score", title="Punteggio Ori:"),
             alt.Tooltip("Silver Score", title="Punteggio Argenti:"),
             alt.Tooltip("Bronze", title="Punteggio Bronzi:"))
).properties(
    title = alt.Title(
        text="Punteggio totale di medaglie vinte",
        fontSize=18,
        subtitle="Punteggio: Oro - 3pt; Argento - 2pt; Bronzo - 1pt",
        subtitleColor="gray",
        subtitleFontStyle="italic"
    )
).interactive() # Attiviamo l'interazione (ci si può spostare nel grafico trascinando il mouse)

# Creiamo la variabile "last_points" che mi trova l'ultimo punto nel grafico per ogni paese
last_points = (
    df_filtered.sort("Year")
    .group_by("Country Name")
    .tail(1)
)

# Creiamo le etichette
text = alt.Chart(last_points).mark_text(    # Grazie alla variabile "last_points", riusciamo ad aggiungere il nome del paese alla fine
    align="left",
    dx=5,  # distanza orizzontale dall’ultimo punto
    size=15
).encode(   # Codifichiamo le etichette come il grafico
    x="Year",
    y="Perc Medals Share",
    text="Country Name",
    color="Country Name"
)

# Disegniamo 2 linee come riferimento agli assi
x_axis_line = alt.Chart(last_points).mark_rule(color="white", strokeWidth=2).encode(
    x=alt.datum(1896)
)
y_axis_line = alt.Chart(last_points).mark_rule(color="white", strokeWidth=2).encode(
    y=alt.datum(0)
)

# Sovrapponiamo la base, le etichette e i due assi
chart4 = base + text + x_axis_line + y_axis_line
st.altair_chart(chart4, use_container_width=True)   # Stampiamo il grafico a video

### Dataset "Popolazione_mondiale_1960-2024.csv"
## Preprocessing
df_pop = (
    pl.read_csv("Popolazione_mondiale_1960-2024.csv", skip_rows=4)  # Leggiamo il file .csv e saltiamo le prime 4 righe che non servono
    .unpivot(   # Rendiamo tidy il dataset
        index=("Country Name"), # Blocchiamo la colonna "Country Name"
        on=(str(y) for y in range(1960, 2025)), # Prendiamo tutti gli anni
        variable_name="Year",   # Creiamo la colonna "Year", dove andranno tutti gli anni
        value_name="Population" # Creiamo la colonna "Population", dove andranno tutti i valori della popolazione per paese, anno per anno
    )
    .with_columns(  # Definiamo il tipo di dato delle colonne "Population" e "Year"
        pl.col("Population").cast(pl.Int64),    # I valori della popolazione sono grandi, quindi usiamo un Int64
        pl.col("Year").cast(pl.Int32)   # I valori degli anni sono piccoli, quindi usiamo un Int32
    )
    .sort("Country Name")   # Riordiniamo il dataset in ordine alfabetico 
    .filter(pl.col("Country Name").is_in(naz_selez),  # Riduciamo il dataset alle nazioni che ci interessano
            pl.col("Year")%4 == 0   # Prendiamo solo gli anni delle edizioni (sono divisibili per 4, quindi è semplice selezionarli)
    )
)

# Creiamo la variabile "pop1960" che trova il valore della popolazione del 1960 di ogni paese
pop1960 = (
    df_pop.filter(pl.col("Year") == 1960)   # Selezioniamo nella colonna "Year" l'anno 1960
          .select(  # Creiamo una nuova colonna dove inseriamo la popolazione del 1960 di ogni paese
              pl.col("Country Name"),
              pl.col("Population").alias("Popolaz 1960")    # Chiamiamo la nuova colonna "Popolaz 1960"    
          )
)

# Inseriamo la colonna appena creata nel dataset "df_pop"
df_pop = (
    df_pop.join(pop1960, on="Country Name", how="left") # Inseriamo la colonna
   .with_columns(   # Creiamo la colonna "Perc Growth Base" che calcola la crescita % della popolazione rispetto al 1960
    (((pl.col("Population") - pl.col("Popolaz 1960")) / pl.col("Popolaz 1960"))*100).round(2).alias("Perc Growth Base")
   ).with_columns(
       (pl.col("Perc Growth Base").cast(pl.Utf8) + "%").alias("Etichetta")   # Etichetta per il tooltip, formato (valore) + %
   )
)

### Grafico 5
## Crescita demografica percentuale rispetto al 1960
# (Per spiegazione codice vedi "Grafico 4")
base = alt.Chart(df_pop).mark_line(point=True).encode(
    x=alt.X("Year", title="Anno"),
    y=alt.Y("Perc Growth Base", title="Crescita Percentuale"),
    color=alt.Color("Country Name", title="Nazione", legend=None),
    tooltip=(alt.Tooltip("Country Name", title="Paese:"),
             alt.Tooltip("Year", title="Anno:"),
             alt.Tooltip("Population", title="Popolazione:"),
             alt.Tooltip("Etichetta", title="Crescita (%) rispetto al 1960:"))
).properties(
    title=alt.Title("Crescita demografica percentuale rispetto al 1960",
                    fontSize=18,
    ),
    height=450,
    width=550
).interactive()
last_points = (
    df_pop.sort("Year")
    .group_by("Country Name")
    .tail(1)
)
text = alt.Chart(last_points).mark_text(
    align="left",
    dx=5,
    size=15
).encode(
    x="Year",
    y="Perc Growth Base",
    text="Country Name",
    color="Country Name"
)
x_axis_line = alt.Chart(last_points).mark_rule(color="white", strokeWidth=2).encode(
    x=alt.datum(1960)
)
y_axis_line = alt.Chart(last_points).mark_rule(color="white", strokeWidth=2).encode(
    y=alt.datum(0)
)
chart5 = base + text + x_axis_line + y_axis_line

## Grafico 5_2
# Creiamo un grafico per visualizzare nel dettaglio il grafico principale 
chart5_2 = alt.Chart(df_pop).mark_area(point=True).encode( 
    x=alt.X("Year", title="Anno"),
    y=alt.Y("Perc Growth Base", title="(%)"),
    color=alt.Color("Country Name", title="Paesi"),
    row=alt.Row("Country Name", title="Paese"), # Suddividiamo ogni paese in 6 grafici diversi
    tooltip=(alt.Tooltip("Country Name", title="Paese:"),
             alt.Tooltip("Year", title="Anno:"),
             alt.Tooltip("Population", title="Popolazione:"),
             alt.Tooltip("Etichetta", title="Crescita (%) rispetto al 1960:"))
).properties(   # Regoliamo le dimensioni del grafico
    height=56,
    width=575
)  

# Stampiamo a video i 2 grafici, uno a fianco all'altro
chart5 | chart5_2

### Dataset "GDP_mondiale_1960-2024.csv"
## Preprocessing
# Creiamo il dataset "df_GDP" e lo sistemiamo
df_GDP = (
    pl.read_csv("GDP_mondiale_1960-2024.csv", ignore_errors=True)   # Leggiamo il file .csv (ignoriamo gli errori, inutili ai fini della realizzazione del progetto)
    .drop(pl.col("Code"))   # Elimianiamo la colonne inutile
    .rename({"Entity": "Country Name", "GDP (constant 2015 US$)" : "GDP"})  # Rinominiamo le colonne "Entity" e "GDP (constant 2015 US$)" per semplicità
    .with_columns((pl.col("GDP") / 1E9).round(2).alias("GDP per bilion"))   # Creiamo una nuova colonna per semplificare i valori dei vari GDP
    .sort("Country Name")   # Riordiniamo il dataset in ordine alfabetico
    .filter(pl.col("Country Name").is_in(naz_selez),  # Riduciamo il dataset alle nazioni che ci interessano
            pl.col("Year")%4 == 0   # Prendiamo solo gli anni delle edizioni (sono divisibili per 4, quindi è semplice selezionarli)
            )
)

# Creiamo la variabile "GDP1960" che trova il valore del GDP del 1960 di ogni paese
GDP1960 = (
    df_GDP.filter(pl.col("Year") == 1960)   # Selezioniamo nella colonna "Year" l'anno 1960
          .select(  # Creiamo una nuova colonna dove inseriamo il GDP del 1960 di ogni paese
              pl.col("Country Name"),
              pl.col("GDP per bilion").alias("GDP 1960")    # Chiamiamo la nuova colonna "GDP 1960"
          )
)

# Inseriamo la colonna appena creata nel dataset "df_pop"
df_GDP = (
    df_GDP.join(GDP1960, on="Country Name", how="left") # Inseriamo la colonna
   .with_columns(   # Creiamo la colonna "Perc Growth GDP Base" che calcola la crescita % del GDP rispetto al 1960
    (((pl.col("GDP per bilion") - pl.col("GDP 1960")) / pl.col("GDP 1960"))*100).round(2).alias("Perc Growth GDP Base")
   ).with_columns(
       (pl.col("Perc Growth GDP Base").cast(pl.Utf8) + "%").alias("Etichetta")   # Etichetta per il tooltip, formato (valore) + %
   )
)

### Grafico 6
## Crescita economica percentuale rispetto al 1960
# (Per spiegazione codice vedi "Grafico 4")
base = alt.Chart(df_GDP).mark_line(point=True).encode(
    x=alt.X("Year", title="Anno"),
    y=alt.Y("Perc Growth GDP Base", title="Crescita GDP Percentuale (in miliardi di $)"),
    color=alt.Color("Country Name", title="Nazione"),
    tooltip=(alt.Tooltip("Country Name", title="Paese:"),
             alt.Tooltip("Year", title="Anno:"),
             alt.Tooltip("GDP per bilion", title="GDP (in miliardi di $):"),
             alt.Tooltip("Etichetta", title="Crescita GDP (%) rispetto al 1960:"))
).properties(
    title=alt.Title("Crescita economica percentuale rispetto al 1960",
    fontSize=18
    )
).interactive()
last_points = (
    df_GDP.sort("Year")
    .group_by("Country Name")
    .tail(1)
)
text = alt.Chart(last_points).mark_text(
    align="left",
    dx=5,
    size=15
).encode(
    x="Year",
    y="Perc Growth GDP Base",
    text="Country Name",
    color="Country Name"
)
x_axis_line = alt.Chart(last_points).mark_rule(color="white", strokeWidth=2).encode(
    x=alt.datum(1960)
)
y_axis_line = alt.Chart(last_points).mark_rule(color="white", strokeWidth=2).encode(
    y=alt.datum(0)
)
chart6 = base + text + x_axis_line + y_axis_line
chart6


#######################################################################################################################################
### Medaglie per numero di abitanti e per GDP
st.header("***:orange[Intrecciamo i dati]***")

## Creazione dataset
# df_pop e df_GDP sono in formato tidy e quindi pronti per essere uniti in un unico dataset, df_olimpiadi è da sistemare
# (Togliere il commento per vedere lo stato dei dataset)
# df_olimpiadi

# Creo il nuovo dataset
df_olimpiadi_new = (
    df_olimpiadi
    .drop("Medals Score", "Perc Medals Share", "Gold", "Silver", "Bronze", "Gold Score", "Silver Score", "Total Medals per Year")    # Eliminiamo le colonne inutili
    .filter((pl.col("Year") >= 1960),   # Allineamoci con i dati degli altri dataset
            (pl.col("Country Name").is_in(naz_selez)) # Riduciamo il dataset alle nazioni che ci interessano
    )
    .sort("Country Name")   # Riordiamo il dataset in ordine alfabetico
)
# df_olimpiadi_new   # (Togliere il commento per vedere il nuovo dataset)

## Creazione dataset finale, che l'unione dei 3 dataset
# Creo un dataset temporaneo unendo i primi 2 dataset sulla base delle colonne "Country Name" e "Year"
df_temp = df_olimpiadi_new.join(df_pop, on=["Country Name", "Year"], how="inner")

# Creo il dataset finale unendo il dataset temporaneo e df_GDP sulla base delle colonne "Country Name" e "Year"
df_final = df_temp.join(df_GDP, on=["Country Name", "Year"], how="inner")

# Eliminiamo le colonne inutili
df_final = (
    df_final
    .drop("Popolaz 1960", "GDP 1960", "Perc Growth Base", "Perc Growth GDP Base", "GDP per bilion")
)

# Aggiungo 2 nuove colonne: "Medals per Milion of Abitants" e "Medals per 100B of GDP"
# "Perc Medals per Milion of Abitants": rapporto tra il numero di medaglie vinte da un paese e la sua popolazione (divisa per 1M)
# "Perc Medals per 100B of GDP": rapporto tra il numero di medaglie vinte da un paese e il suo GDP (diviso per 100 miliardi)
df_final = (
    df_final
    .with_columns(((pl.col("Total Medals") / pl.col("Population")*1E6).round(2).alias("Medals per Milion of Abitants")),
                  ((pl.col("Total Medals") / pl.col("GDP")*1E11).round(2).alias("Medals per 100B of GDP"))
    )
)

# df_final  # (Togliere il commento per vedere il nuovo dataset)

### Grafico 7
## Percentuale di medaglie vinte ogni milione di abitanti
# (Per spiegazione codice vedi "Grafico 4")
base = alt.Chart(df_final).mark_line(point=True).encode(
    x=alt.X("Year", title="Anno"),
    y=alt.Y("Medals per Milion of Abitants", title="Medaglie ogni milione di abitanti"),
    text="Country Name",
    color=alt.Color("Country Name", title="Nazione", legend=None),
    tooltip=(alt.Tooltip("Country Name", title="Paese:"),
             alt.Tooltip("Year", title="Anno:"),
             alt.Tooltip("Total Medals", title="Medaglie vinte:"),
             alt.Tooltip("Population", title="Abitanti:"),
             alt.Tooltip("Medals per Milion of Abitants", title="Medaglie ogni milione di abitanti:")) 
).properties(
    title = alt.Title(
        text="Medaglie ogni Milione di Abitanti",
        fontSize=18,
        subtitle="(Medaglie vinte / Abitanti) x 1.000.000",
        subtitleColor="gray",
        subtitleFontStyle="italic"
    ),
    height=450,
    width=550
).interactive()
last_points = (
    df_final
    .group_by("Country Name")
    .tail(1)
)
text = alt.Chart(last_points).mark_text(
    align="left",
    dx=5,
    size=15
).encode(
    x="Year",
    y="Medals per Milion of Abitants",
    text="Country Name",
    color="Country Name"
)
x_axis_line = alt.Chart(last_points).mark_rule(color="white", strokeWidth=2).encode(
    x=alt.datum(1960)
)
y_axis_line = alt.Chart(last_points).mark_rule(color="white", strokeWidth=2).encode(
    y=alt.datum(0)
)
chart7 = base + text + x_axis_line + y_axis_line

# (Per spiegazione grafico vedi "Grafico 5_2")
chart7_2 = alt.Chart(df_final).mark_area(point=True).encode(
    x=alt.X("Year", title="Anno"),
    y=alt.Y("Medals per Milion of Abitants", title="(%)"),
    color=alt.Color("Country Name", title="Paesi"),
    row=alt.Row("Country Name", title="Paese"),
    tooltip=(alt.Tooltip("Country Name", title="Paese:"),
             alt.Tooltip("Year", title="Anno:"),
             alt.Tooltip("Total Medals", title="Medaglie vinte:"),
             alt.Tooltip("Population", title="Abitanti:"),
             alt.Tooltip("Medals per Milion of Abitants", title="Medaglie ogni milione di abitanti:")) 
).properties(
    height=56,
    width=575
)
chart7 | chart7_2

### Grafico 8
## Percentuale di medaglie vinte ogni 100 miliardi di GDP
# (Per spiegazione codice vedi "Grafico 4")
base = alt.Chart(df_final).mark_line(point=True).encode(
    x=alt.X("Year", title="Anno"),
    y=alt.Y("Medals per 100B of GDP", title="Medaglie ogni 100 miliardi di GDP"),
    text="Country Name",
    color=alt.Color("Country Name", title="Nazione"),
    tooltip=(alt.Tooltip("Country Name", title="Paese:"),
             alt.Tooltip("Year", title="Anno:"),
             alt.Tooltip("Total Medals", title="Medaglie vinte:"),
             alt.Tooltip("GDP", title="GDP:"),
             alt.Tooltip("Medals per 100B of GDP", title="Medaglie ogni 100B$ di GDP:")) 
).properties(
    title = alt.Title(
        text="Chi sfrutta meglio il GDP?",
        fontSize=18,
        subtitle="(Medaglie vinte / GDP) x 100.000.000.000",
        subtitleColor="gray",
        subtitleFontStyle="italic"
    )
).interactive()
last_points = (
    df_final
    .group_by("Country Name")
    .tail(1)
)
text = alt.Chart(last_points).mark_text(
    align="left",
    dx=5,
    size=15
).encode(
    x="Year",
    y="Medals per 100B of GDP",
    text="Country Name",
    color="Country Name"
)
x_axis_line = alt.Chart(last_points).mark_rule(color="white", strokeWidth=2).encode(
    x=alt.datum(1960)
)
y_axis_line = alt.Chart(last_points).mark_rule(color="white", strokeWidth=2).encode(
    y=alt.datum(0)
)
chart8 = base + text + x_axis_line + y_axis_line
chart8

#######################################################################################################################################
### Top10 VS Resto del Mondo
st.header("***:orange[Top10 VS Resto del Mondo]***")

## Creazione dataset
# Creiamo un lista contenente i 10 paesi (N.B: includiamo anche "West Germany" e "East Germany" considerandole come Germania)
# (I 10 paesi scelti sono i primi 10 del medagliere complessivo di tutte le edizioni, aggiornato a Parigi 2024)
top10_naz = ["United States", "China", "Russia", "France", "Italy", "Great Britain", "Germany", "West Germany", "East Germany", "Japan", "Australia", "Hungary"]

## Creazione dataset df_vs
# "Creiamo" un nuovo dataset aggiungendo al dataset "df_olimpiadi" una nuova colonna che etichetta i paesi come "Top10" oppure come "Rest of the World" 
df_vs = (df_olimpiadi
         .with_columns(
         (pl.when(pl.col("Country Name").is_in(top10_naz))   # Selezioniamo i 10 paesi
         .then(pl.lit("Top10"))  # Etichettiamoli come "Top10" se fanno parte della lista
         .otherwise(pl.lit("Rest of the World")) # Etichettiamoli come "Rest of the World" se non fanno parte della lista
         ).alias("Top10 VS Rest of the World"))  # Chiamiamo la nuova colonna "Top10 VS Rest of the World"
)

# Nel nuovo dataset, aggiungiamo una colonna per il conteggio delle medaglie vinte, in ogni edizione, dai Top10 e dal resto del mondo
df_vs = (df_vs.group_by("Year", "Top10 VS Rest of the World", "Total Medals per Year")
        .agg(
            pl.col("Total Medals").sum().alias("Medals"))
        .sort("Year", "Medals", descending=True)
)

# Aggiungiamo una nuova colonna che calcola la percentuale delle medaglie vinte
df_vs = df_vs.with_columns(
    ((pl.col("Medals") / pl.col("Total Medals per Year"))*100).round(2).alias("Perc Top10 - Rest of the World")
).with_columns( # Aggiungiamo una nuova colonna per una migliore visualizzazione nel tooltip
    (pl.col("Perc Top10 - Rest of the World").cast(pl.Utf8) + "%").alias("Etichetta")   # Formato (valore) + %
)

### Grafico 9
## Percentuale di medaglie vinte dai Top10 e dal resto del mondo
# (Per spiegazione codice vedi "Grafico 4")
base = alt.Chart(df_vs).mark_line(point=True).encode(
    x=alt.X("Year", title="Anno"),
    y=alt.Y("Perc Top10 - Rest of the World", title="Top10 - Resto del Mondo"),
    color=alt.Color("Top10 VS Rest of the World", title="Legenda:", scale=alt.Scale(range=("orange", "red"))),
    tooltip=(alt.Tooltip("Year", title="Anno:"),
             alt.Tooltip("Medals", title="Medaglie vinte:"),
             alt.Tooltip("Total Medals per Year", title="Medaglie totali:"),
             alt.Tooltip("Etichetta", title="(%) di medaglie vinte:"))
).properties(
    title = alt.Title(
        text="Percentuale di medaglie vinte dai Top10 e dal Resto del Mondo",
        fontSize=18,
        )
).interactive()
last_points = (
    df_vs.sort("Year")
    .group_by("Top10 VS Rest of the World")
    .tail(1)
)
text = alt.Chart(last_points).mark_text(
    align="left",
    dx=5,
    size=15
).encode(
    x="Year",
    y="Perc Top10 - Rest of the World",
    text="Top10 VS Rest of the World",
    color="Top10 VS Rest of the World"
)
x_axis_line = alt.Chart(last_points).mark_rule(color="white", strokeWidth=2).encode(
    x=alt.datum(1960)
)
y2_axis_line = alt.Chart(last_points).mark_rule(color="white", strokeWidth=2).encode(
    y=alt.datum(0)
)
y_axis_line = alt.Chart(last_points).mark_rule(color="grey", strokeWidth=1, strokeDash=[7,5]).encode(
    y=alt.datum(50)
)
chart9 = base + text + x_axis_line + y_axis_line + y2_axis_line
chart9

### Creazione dataset
## Creiamo un nuovo dataset per la rappresentazione dei dati % sulla suddivisione della popolazione
# Codice e spiegazione uguali df_pop , con la differenza che qui togliamo il filtro relativo ai 6 paesi d'interesse e rinominiamo la Russia e la Gran Bretagna
df_pop_new = (
    pl.read_csv("Popolazione_mondiale_1960-2024.csv", skip_rows=4)
    .unpivot(
        index=("Country Name"),
        on=(str(y) for y in range(1960, 2025)), 
        variable_name="Year",
        value_name="Population" 
    )
    .with_columns( 
        pl.col("Population").cast(pl.Int64),
        pl.col("Year").cast(pl.Int32),
        pl.col("Country Name").replace(("Russian Federation", "United Kingdom"), ("Russia", "Great Britain"))
    )
    .sort("Country Name")   
    .filter(pl.col("Year")%4 == 0
    )
)

# Creiamo una variabile che crea una colonna prendendo come dati la riga "World" del dataset (Popolazione mondiale anno per anno) 
world_df = (
    df_pop_new.filter(pl.col("Country Name") == "World")    # Selezioniamo nella colonna "Country Name" la variabile "World"
      .select(  # Selezioniamo le colonne d'interesse
          pl.col("Year"),
          pl.col("Population").alias("Pop Tot")
      )
)

# Inseriamo la nuova colonna nel nostro dataset
df_pop_new = df_pop_new.join(world_df, on="Year", how="left")

# Codice e spiegazione uguali df_vs
df_pop_new = (df_pop_new
              .with_columns(
              (pl.when(pl.col("Country Name").is_in(top10_naz))
              .then(pl.lit("Top10"))
              .otherwise(pl.lit("Rest of the World")) 
              ).alias("Top10 VS Rest of the World"))
              .drop("Country Name").sort("Year", descending=True).filter(pl.col("Top10 VS Rest of the World") == "Top10")
)

# Sommiamo le popolazioni dei paesi "Top10" e creiamo 2 nuove colonne con le percentuali della popolazione dei Top10 e del resto del mondo
df_pop_new = (df_pop_new.group_by("Year", "Top10 VS Rest of the World", "Pop Tot")
        .agg(
            pl.col("Population").sum().alias("Pop Tot Top10"))
        .with_columns(
            ((pl.col("Pop Tot Top10") / pl.col("Pop Tot"))*100).alias("Top10")
        )
        .with_columns(
            (100 - pl.col("Top10")).alias("Rest of the World")
        ).drop("Pop Tot Top10").sort("Year", descending=True)
)

# Sistemiamo il nostro dataset in formato long (colonne: "Year", "Top10 VS Rest of the World", "Pop Tot", "Percentage")
df_pop_new = df_pop_new.unpivot(
    index=("Year", "Pop Tot"),
    on=("Top10", "Rest of the World"),
    variable_name="Top10 VS Rest of the World",
    value_name="Percentage"
).sort("Year", descending=True)

### Grafico 10
## Popolazione percentuale negli anni
# (Per spiegazione codice vedi "Grafico 4")
base = alt.Chart(df_pop_new).mark_line(point=True).encode(
    x=alt.X("Year", title="Anno"),
    y=alt.Y("Percentage", title="Perc Pop Top10"),
    color=alt.Color("Top10 VS Rest of the World", title="Legenda:", scale=alt.Scale(range=("orange", "red"))),
    tooltip=(alt.Tooltip("Year", title="Anno:"),
             alt.Tooltip("Pop Tot", title="Popolazione Totale:"))
).properties(
    title = alt.Title(
        text="Suddivisione della popolazione mondiale",
        fontSize=18,
        )
).interactive()
last_points = (
    df_pop_new.sort("Year")
    .group_by("Top10 VS Rest of the World")
    .tail(1)
)
text = alt.Chart(last_points).mark_text(
    align="left",
    dx=5,
    size=15
).encode(
    x="Year",
    y="Percentage",
    text="Top10 VS Rest of the World",
    color="Top10 VS Rest of the World"
)
x_axis_line = alt.Chart(last_points).mark_rule(color="white", strokeWidth=2).encode(
    x=alt.datum(1960)
)
y_axis_line = alt.Chart(last_points).mark_rule(color="grey", strokeWidth=1, strokeDash=[7,5]).encode(
    y=alt.datum(50)
)
y2_axis_line = alt.Chart(last_points).mark_rule(color="white", strokeWidth=2).encode(
    y=alt.datum(0)
)
chart10 = base + text + x_axis_line + y_axis_line + y2_axis_line
chart10

### Creazione dataset

df_GDP_new = (
    pl.read_csv("GDP_mondiale_1960-2024.csv", ignore_errors=True)
    .drop(pl.col("Code" )) 
    .rename({"Entity": "Country Name", "GDP (constant 2015 US$)" : "GDP"}) 
    .with_columns((pl.col("GDP") / 1E9).round(2).alias("GDP per bilion"))
    .sort("Country Name")
    .filter(pl.col("Year")%4 == 0)
)

world_df = (
    df_GDP_new.filter(pl.col("Country Name") == "World")
      .select(
          pl.col("Year"),
          pl.col("GDP per bilion").alias("GDP World per Bilion")
      )
)
df_GDP_new = df_GDP_new.join(world_df, on="Year", how="left").drop("GDP")

df_GDP_new = (df_GDP_new
              .with_columns(
              (pl.when(pl.col("Country Name").is_in(top10_naz))   # Selezioniamo i 10 paesi
              .then(pl.lit("Top10"))  # Etichettiamoli come "Top10" se fanno parte della lista
              .otherwise(pl.lit("Rest of the World")) # Etichettiamoli come "Rest of the World" se non fanno parte della lista
              ).alias("Top10 VS Rest of the World"))  # Chiamiamo la nuova colonna "Top10 VS Rest of the World"
              .drop("Country Name").sort("Year", descending=True).filter(pl.col("Top10 VS Rest of the World") == "Top10")
)

df_GDP_new = (df_GDP_new.group_by("Year", "Top10 VS Rest of the World", "GDP World per Bilion")
        .agg(
            pl.col("GDP per bilion").sum().alias("GDP Tot Top10"))
        .with_columns(
            ((pl.col("GDP Tot Top10") / pl.col("GDP World per Bilion"))*100).alias("Top10")
        )
        .with_columns(
            (100 - pl.col("Top10")).alias("Rest of the World")
        ).sort("Year", descending=True)
)

df_GDP_new = df_GDP_new.unpivot(
    index=("Year", "GDP Tot Top10"),
    on=("Top10", "Rest of the World"),
    variable_name="Top10 VS Rest of the World",
    value_name="Percentage"
).sort("Year", descending=True)

### Grafico 11
## GDP percentuale negli anni
# (Per spiegazione codice vedi "Grafico 4")
base = alt.Chart(df_GDP_new).mark_line(point=True).encode(
    x=alt.X("Year", title="Anno"),
    y=alt.Y("Percentage", title="Perc Pop Top10"),
    color=alt.Color("Top10 VS Rest of the World", title="Legenda:", scale=alt.Scale(range=("orange", "red"))),
    tooltip=((alt.Tooltip("Year", title="Anno:")),
             (alt.Tooltip("GDP Tot Top10", title="GDP:")))
).properties(
    title = alt.Title(
        text="Distribuzione del GDP mondiale",
        fontSize=18,
        )
).interactive()
last_points = (
    df_GDP_new.sort("Year")
    .group_by("Top10 VS Rest of the World")
    .tail(1)
)
text = alt.Chart(last_points).mark_text(
    align="left",
    dx=5,
    size=15
).encode(
    x="Year",
    y="Percentage",
    text="Top10 VS Rest of the World",
    color="Top10 VS Rest of the World"
)
x_axis_line = alt.Chart(last_points).mark_rule(color="white", strokeWidth=2).encode(
    x=alt.datum(1960)
)
y_axis_line = alt.Chart(last_points).mark_rule(color="grey", strokeWidth=1, strokeDash=[7,5]).encode(
    y=alt.datum(50)
)
y2_axis_line = alt.Chart(last_points).mark_rule(color="white", strokeWidth=2).encode(
    y=alt.datum(0)
)
chart12 = base + text + x_axis_line + y_axis_line + y2_axis_line
chart12
### Cose da fare: - Scrivere l'analisi
#                 - Dettagli grafici (es. alcuni titoli dei grafici sono buggati --> usa st.markdown() o st.subheader())