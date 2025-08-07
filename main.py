import streamlit as st
import polars as pl
import altair as alt

st.title("ANALISI DELL'ANDAMENTO OLIMPICO E IL LEGAME CON FATTORI ECONOMICI E DEMOGRAFICI")
st.header("Top 10 del medagliere olimpico per edizione")

### Dataset "Country_Medals.csv"
## Preprocessing
df_olimpiadi = (
    # Leggo il file csv
    pl.read_csv("Country_Medals.csv")
    .rename({"Country_Name": "Country Name"})
    .drop("Country_Code", "Host_city", "Host_country")
    .sort(pl.col("Year"))
    # Creo una colonna chiamata "Total Medals", che è la somma delle 3 colonne "Gold", "Silver", "Bronze"
    # Creo una colonna chiamata "Medals Value", che attribuisce un valore di 3, 2 e 1, rispettivamente per ogni medaglia oro, argento e bronzo
    .with_columns((pl.col("Gold") + pl.col("Silver") + pl.col("Bronze")).alias("Total Medals"),
                  (3*pl.col("Gold")).alias("Gold Score"),
                  (2*pl.col("Silver")).alias("Silver Score"),
                  (3*pl.col("Gold") + 2*pl.col("Silver") + pl.col("Bronze")).alias("Medals Score"),
                  (pl.col("Country Name").str.replace("Republic of China", "China"))
    )
)

df_olimpiadi = df_olimpiadi.join(
    df_olimpiadi.group_by("Year")
          .agg(
              pl.col("Total Medals").sum().alias("Total Medals per Year")
            ),
    on="Year"
).with_columns(
    ((pl.col("Total Medals") / pl.col("Total Medals per Year"))*100).round(2).alias("Perc Medals Share")
)

## Creo slider anni
anni = df_olimpiadi.select("Year").unique().sort("Year").to_series().to_list()
anno_selez = st.slider("Seleziona anno", min_value=min(anni), max_value=max(anni), step=4)
anno_filt = df_olimpiadi.filter(pl.col("Year") == anno_selez)

## Top 10
# Prendo solo i primi 10 paesi
top10 = anno_filt.head(10)

### Grafico 1
## Numero totale di medaglie vinte 
base = alt.Chart(top10).mark_bar().encode(
    x=alt.X("Total Medals", title="Numero medaglie"), 
    y=alt.Y("Country Name", sort="-x", title="Paese"),
    color=alt.Color("Country Name", title="Nazione", legend=None),
    tooltip=(alt.Tooltip("Total Medals", title="Medaglie vinte:"),
             alt.Tooltip("Gold", title="Ori:"),
             alt.Tooltip("Silver", title="Argenti:"),
             alt.Tooltip("Bronze", title="Bronzi:"))
).properties(
    title=f"Numero totale di medaglie vinte - Anno: {anno_selez}"
)
text = alt.Chart(top10).mark_text(
    align="left",
    dx=5
).encode(
    x="Total Medals",
    y=alt.Y("Country Name", sort="-x", title="Paese"),
    text="Total Medals",
    color="Country Name"
)
chart = base + text
st.altair_chart(chart, use_container_width=True)

### Grafico 2
## Punteggio totale di medaglie vinte
base = alt.Chart(top10).mark_bar().encode(
    x=alt.X("Medals Score", title="Punteggio medaglie"),
    y=alt.Y("Country Name", sort="-x", title="Paese"),
    color=alt.Color("Country Name", title="Nazione", legend=None),
    tooltip=(alt.Tooltip("Medals Score", title="Totale Punteggio:"),
             alt.Tooltip("Gold Score", title="Punteggio Ori:"),
             alt.Tooltip("Silver Score", title="Punteggio Argenti:"),
             alt.Tooltip("Bronze", title="Punteggio Bronzi:"))
).properties(
    title = alt.Title(
        text=f"Punteggio totale di medaglie vinte - Anno: {anno_selez}",
        subtitle="Punteggio: Oro - 3pt; Argento - 2pt; Bronzo - 1pt",
        subtitleColor="gray",
        subtitleFontStyle="italic"
    )
)
text = alt.Chart(top10).mark_text(
    align="left",
    dx=5
).encode(
    x="Medals Score",
    y=alt.Y("Country Name", sort="-x", title="Paese"),
    text="Medals Score",
    color="Country Name"
)
chart2 = base + text
st.altair_chart(chart2, use_container_width=True)

### Primo grafico a torta
## Dominazione (% di medaglie guadagnate sul totale)
base = alt.Chart(top10).encode(
    alt.Theta("Perc Medals Share", title="(%) di medaglie sul totale:").stack(True),
    alt.Color("Country Name", title="Paese:").legend(None)
)
pie = base.mark_arc(outerRadius=120)
text = base.mark_text(radius=160, size=14).encode(text="Country Name")
st.markdown(f"**Distribuzione percentuale delle medaglie - Anno: {anno_selez}**")
st.altair_chart(pie + text, use_container_width=True)

#############################################################################
### Focus su USA, Cina, Italia, Australia, Brasile e Kenya
st.header("Focus su USA, Cina, Italia, Australia, Brasile e Kenya")

## Filtro le 6 nazioni d'interesse
nazioni = ["Italy", "United States", "Brazil", "Kenya", "Australia", "China"]
df_filtered = df_olimpiadi.filter(pl.col("Country Name").is_in(nazioni))

### Grafico 3
## Serie storica del punteggio totale di medaglie vinte (punti: oro - 3, argento - 2, bronzo - 1)
line = alt.Chart(df_filtered).mark_line(point=True).encode(
    x=alt.X("Year", title="Anno"),
    y=alt.Y("Medals Score", title="Punteggio totale di medaglie vinte"),
    text="Country Name",
    color=alt.Color("Country Name", title="Nazione"),
    tooltip=(alt.Tooltip("Country Name", title="Paese:"),
             alt.Tooltip("Year", title="Anno:"),
             alt.Tooltip("Medals Score", title="Totale Punteggio:"),
             alt.Tooltip("Gold Score", title="Punteggio Ori:"),
             alt.Tooltip("Silver Score", title="Punteggio Argenti:"),
             alt.Tooltip("Bronze", title="Punteggio Bronzi:"))
).properties(
    title = alt.Title(
        text="Punteggio totale di medaglie vinte",
        subtitle="Punteggio: Oro - 3pt; Argento - 2pt; Bronzo - 1pt",
        subtitleColor="gray",
        subtitleFontStyle="italic"
    )
).interactive()
last_points = (
    df_filtered.sort("Year")
    .group_by("Country Name")
    .tail(1)
)
text = alt.Chart(last_points).mark_text(
    align="left",
    dx=5  # distanza orizzontale dall’ultimo punto
).encode(
    x="Year",
    y="Medals Score",
    text="Country Name",
    color="Country Name"
)
x_axis_line = alt.Chart(last_points).mark_rule(color="white", strokeWidth=2).encode(
    x=alt.datum(1896)
)
y_axis_line = alt.Chart(last_points).mark_rule(color="white", strokeWidth=2).encode(
    y=alt.datum(0)
)
chart3 = line + text + x_axis_line + y_axis_line
st.altair_chart(chart3, use_container_width=True)

### Dataset "Popolazione_mondiale_1960-2024.csv"
## Preprocessing
df_pop = (
    pl.read_csv("Popolazione_mondiale_1960-2024.csv", skip_rows=4)  # Leggiamo il file .csv e salto le prime 4 righe che non mi servono
    .unpivot(   # Rendiamo tidy il dataset
        index=["Country Name"], # Blocchiamo la colonna "Country Name"
        on=[str(y) for y in range(1960, 2025)], # Prendiamo tutti gli anni
        variable_name="Year",   # Creiamo la colonna "Year", dove andranno tutti gli anni
        value_name="Population" # Creiamo la colonna "Population", dove andranno tutti i valori della popolazione per paese, anno per anno
    )
    .with_columns(  # Definiamo il tipo di dato delle colonne "Population" e "Year"
        pl.col("Population").cast(pl.Int64),    # I valori della popolazione sono grandi, quindi uso un Int64
        pl.col("Year").cast(pl.Int32)   # I valori degli anni sono piccoli, quindi uso un Int32
    )
    .sort("Country Name")   # Riordiniamo il dataset in ordine alfabetico 
    .filter(pl.col("Country Name").is_in(nazioni),  # Riduciamo il dataset alle nazioni che ci interessano
            pl.col("Year")%4 == 0   # Prendiamo solo gli anni delle edizioni
            )
)
pop1960 = (
    df_pop.filter(pl.col("Year") == 1960)
          .select(
              pl.col("Country Name"),
              pl.col("Population").alias("Popolaz 1960")
          )
)
df_pop = (
    df_pop.join(pop1960, on="Country Name", how="left")
   .with_columns(
    (((pl.col("Population") - pl.col("Popolaz 1960")) / pl.col("Popolaz 1960"))*100).round(2).alias("Perc Growth Base")
   )
)

### Grafico 4
## Crescita demografica percentuale rispetto al 1960
# (Per spiegazione codice vedi "Grafico 3")
line = alt.Chart(df_pop).mark_line(point=True).encode(
    x=alt.X("Year", title="Anno"),
    y=alt.Y("Perc Growth Base", title="Crescita Percentuale"),
    color=alt.Color("Country Name", title="Nazione", legend=None),
    tooltip=(alt.Tooltip("Country Name", title="Paese:"),
             alt.Tooltip("Year", title="Anno:"),
             alt.Tooltip("Population", title="Popolazione:"),
             alt.Tooltip("Perc Growth Base", title="Crescita (%) rispetto al 1960:"))
).properties(
    title="Crescita demografica percentuale rispetto al 1960"
).interactive()
last_points = (
    df_pop.sort("Year")
    .group_by("Country Name")
    .tail(1)
)
text = alt.Chart(last_points).mark_text(
    align="left",
    dx=5  # distanza orizzontale dall’ultimo punto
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
chart4 = line + text + x_axis_line + y_axis_line

chart4_2 = alt.Chart(df_pop).mark_area(point=True).encode(
    x=alt.X("Year", title="Anno"),
    y=alt.Y("Perc Growth Base", title="(%)"),
    color=alt.Color("Country Name", title="Paesi"),
    row=alt.Row("Country Name", title="Paese"),
    tooltip=(alt.Tooltip("Country Name", title="Paese:"),
             alt.Tooltip("Year", title="Anno:"),
             alt.Tooltip("Population", title="Popolazione:"),
             alt.Tooltip("Perc Growth Base", title="Crescita (%) rispetto al 1960:"))
).properties(height=50, width=400)
chart4 | chart4_2

### Dataset "GDP_mondiale_1960-2024.csv"
## Preprocessing
df_GDP = (
    pl.read_csv("GDP_mondiale_1960-2024.csv", ignore_errors=True)
    .drop(pl.col("Code"))
    .rename({"Entity": "Country Name", "GDP (constant 2015 US$)" : "GDP"})
    .with_columns((pl.col("GDP") / 1E9).round(2).alias("GDP per bilion"))
    .sort("Country Name")
    .filter(pl.col("Country Name").is_in(nazioni),
            pl.col("Year")%4 == 0
            )
)
GDP1960 = (
    df_GDP.filter(pl.col("Year") == 1960)
          .select([
              pl.col("Country Name"),
              pl.col("GDP per bilion").alias("GDP 1960")
          ])
)
df_GDP = (
    df_GDP.join(GDP1960, on="Country Name", how="left")
   .with_columns(
    (((pl.col("GDP per bilion") - pl.col("GDP 1960")) / pl.col("GDP 1960"))*100).round(2).alias("Perc Growth GDP Base")
   )
)

### Grafico 5
## Crescita economica percentuale rispetto al 1960
# (Per spiegazione codice vedi "Grafico 3")
line = alt.Chart(df_GDP).mark_line(point=True).encode(
    x=alt.X("Year", title="Anno"),
    y=alt.Y("Perc Growth GDP Base", title="Crescita GDP Percentuale (in miliardi di $)"),
    color=alt.Color("Country Name", title="Nazione"),
    tooltip=(alt.Tooltip("Country Name", title="Paese:"),
             alt.Tooltip("Year", title="Anno:"),
             alt.Tooltip("GDP per bilion", title="GDP (in miliardi di $):"),
             alt.Tooltip("Perc Growth GDP Base", title="Crescita GDP (%) rispetto al 1960:"))
).properties(
    title="Crescita economica percentuale rispetto al 1960"
).interactive()
last_points = (
    df_GDP.sort("Year")
    .group_by("Country Name")
    .tail(1)
)
text = alt.Chart(last_points).mark_text(
    align="left",
    dx=5  # distanza orizzontale dall’ultimo punto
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
chart5 = line + text + x_axis_line + y_axis_line
chart5


#######################################################################################################################################
### Medaglie per numero di abitanti e per GDP
## Creazione dataset
# df_pop e df_GDP sono in formato tidy e quindi pronti per essere uniti in un unico dataset, df_olimpiadi è da sistemare
# (Togliere i commenti per vedere lo stato dei dataset)
# df_olimpiadi

### Sistemiamo df_olimpiadi per poter unirlo unire con df_pop e df_GDP
# Inverto l'ordine delle colonne "Year" e "Country Name" 
cols = df_olimpiadi.columns # Prendiamo le colonne
new_order = [cols[1], cols[0]] + cols[2:]   # Invertiamo le prime due colonne lasciando uguale l'ordine delle restanti
df_olimpiadi = df_olimpiadi.select(new_order)   # Modifichiamo il dataset con il nuovo ordine

# Creo il nuovo dataset
df_olimpiadi_new = (
    df_olimpiadi
    .drop("Medals Score", "Perc Medals Share", "Gold", "Silver", "Bronze", "Gold Score", "Silver Score", "Total Medals per Year")    # Eliminiamo le colonne inutili
    .filter((pl.col("Year") >= 1960),   # Allineamoci con i dati degli altri dataset
            (pl.col("Country Name").is_in(nazioni)) # Riduciamo il dataset alle nazioni che ci interessano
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

# Aggiungo 2 nuove colonne: "Perc Medals per Milion of Abitants" e "Perc Medals per 100B of GDP"
# "Perc Medals per Milion of Abitants": rapporto tra il numero di medaglie vinte da un paese e la sua popolazione (divisa per 1M)
# "Perc Medals per 100B of GDP": rapporto tra il numero di medaglie vinte da un paese e il suo GDP (diviso per 100 miliardi)
df_final = (
    df_final
    .with_columns(((pl.col("Total Medals") / pl.col("Population")*1E6).round(2).alias("Perc Medals per Milion of Abitants")),
                  ((pl.col("Total Medals") / pl.col("GDP")*1E11).round(2).alias("Perc Medals per 100B of GDP"))
    )
)

# df_final  # (Togliere il commento per vedere il nuovo dataset)

### Grafico 6
## Percentuale di medaglie vinte ogni milione di abitanti
# (Per spiegazione codice vedi "Grafico 3")
line = alt.Chart(df_final).mark_line(point=True).encode(
    x=alt.X("Year", title="Anno"),
    y=alt.Y("Perc Medals per Milion of Abitants", title="(%) di medaglie ogni milione di abitanti"),
    text="Country Name",
    color=alt.Color("Country Name", title="Nazione", legend=None),
    tooltip=(alt.Tooltip("Country Name", title="Paese:"),
             alt.Tooltip("Year", title="Anno:"),
             alt.Tooltip("Total Medals", title="Medaglie vinte:"),
             alt.Tooltip("Population", title="Abitanti:"),
             alt.Tooltip("Perc Medals per Milion of Abitants", title="(%) di medaglie per mil. di abitanti:")) 
).properties(
    title = alt.Title(
        text="Punteggio totale di medaglie vinte",
        subtitle="(Medaglie vinte / Abitanti) x 1.000.000",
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
    dx=5  # distanza orizzontale dall’ultimo punto
).encode(
    x="Year",
    y="Perc Medals per Milion of Abitants",
    text="Country Name",
    color="Country Name"
)
x_axis_line = alt.Chart(last_points).mark_rule(color="white", strokeWidth=2).encode(
    x=alt.datum(1960)
)
y_axis_line = alt.Chart(last_points).mark_rule(color="white", strokeWidth=2).encode(
    y=alt.datum(0)
)
chart6 = line + text + x_axis_line + y_axis_line

# (Per spiegazione grafico vedi "Grafico 4_2")
chart6_2 = alt.Chart(df_final).mark_area(point=True).encode(
    x=alt.X("Year", title="Anno"),
    y=alt.Y("Perc Medals per Milion of Abitants", title="(%)"),
    color=alt.Color("Country Name", title="Paesi"),
    row=alt.Row("Country Name", title="Paese"),
    tooltip=(alt.Tooltip("Country Name", title="Paese:"),
             alt.Tooltip("Year", title="Anno:"),
             alt.Tooltip("Total Medals", title="Medaglie vinte:"),
             alt.Tooltip("Population", title="Abitanti:"),
             alt.Tooltip("Perc Medals per Milion of Abitants", title="(%) di medaglie per mil. di abitanti:")) 
).properties(height=50, width=400)
chart6 | chart6_2

### Grafico 7
## Percentuale di medaglie vinte ogni 100 miliardi di GDP
# (Per spiegazione codice vedi "Grafico 3")
line = alt.Chart(df_final).mark_line(point=True).encode(
    x=alt.X("Year", title="Anno"),
    y=alt.Y("Perc Medals per 100B of GDP", title="(%) di medaglie ogni 100 miliardi di GDP"),
    text="Country Name",
    color=alt.Color("Country Name", title="Nazione"),
    tooltip=(alt.Tooltip("Country Name", title="Paese:"),
             alt.Tooltip("Year", title="Anno:"),
             alt.Tooltip("Total Medals", title="Medaglie vinte:"),
             alt.Tooltip("GDP", title="GDP:"),
             alt.Tooltip("Perc Medals per 100B of GDP", title="(%) di medaglie per 100B di GDP:")) 
).properties(
    title = alt.Title(
        text="Punteggio totale di medaglie vinte",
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
    dx=5  # distanza orizzontale dall’ultimo punto
).encode(
    x="Year",
    y="Perc Medals per 100B of GDP",
    text="Country Name",
    color="Country Name"
)
x_axis_line = alt.Chart(last_points).mark_rule(color="white", strokeWidth=2).encode(
    x=alt.datum(1960)
)
y_axis_line = alt.Chart(last_points).mark_rule(color="white", strokeWidth=2).encode(
    y=alt.datum(0)
)
chart7 = line + text + x_axis_line + y_axis_line
chart7
