import streamlit as st
import polars as pl
import altair as alt

st.title("ANALISI DELL'ANDAMENTO OLIMPICO E IL LEGAME CON FATTORI ECONOMICI E DEMOGRAFICI")
st.header("Top 10 del medagliere olimpico per edizione")

df_olimpiadi = (
    # Leggo il file csv
    pl.read_csv("Country_Medals.csv")
    # Creo una colonna chiamata "Total Medals", che è la somma delle 3 colonne "Gold", "Silver", "Bronze"
    # Creo una colonna chiamata "Medals Value", che attribuisce un valore di 3, 2 e 1, rispettivamente per ogni medaglia oro, argento e bronzo
    .with_columns((pl.col("Gold") + pl.col("Silver") + pl.col("Bronze")).alias("Total Medals"),
                    (3*pl.col("Gold")).alias("Gold Score"),
                    (2*pl.col("Silver")).alias("Silver Score"),
                    (3*pl.col("Gold") + 2*pl.col("Silver") + pl.col("Bronze")).alias("Medals Score")
                )
    )

## Creo slider anni
anni = df_olimpiadi.select("Year").unique().sort("Year").to_series().to_list()
anno_selez = st.slider("Seleziona anno", min_value=min(anni), max_value=max(anni), step=4)
anno_filt = df_olimpiadi.filter(pl.col("Year") == anno_selez)

## Top 10
# Prendo solo i primi 10 paesi
top10 = anno_filt.head(10)

chart = alt.Chart(top10).mark_bar().encode(
    x = alt.X("Total Medals", title="Numero medaglie"), 
    y = alt.Y("Country_Name", sort="-x", title="Paese"),
    tooltip=[alt.Tooltip("Total Medals", title="Medaglie vinte:"),
             alt.Tooltip("Gold", title="Ori:"),
             alt.Tooltip("Silver", title="Argenti:"),
             alt.Tooltip("Bronze", title="Bronzi:")]  
).properties(
    title=f"Medagliere olimpico per numero totale di medaglie vinte - Anno: {anno_selez}"
)

med_values = alt.Chart(top10).mark_bar().encode(
    x = alt.X("Medals Score", title="Punteggio medaglie"),
    y = alt.Y("Country_Name", sort="-x", title="Paese"),
    tooltip=[alt.Tooltip("Medals Score", title="Totale Punteggio:"),
             alt.Tooltip("Gold Score", title="Punteggio Ori:"),
             alt.Tooltip("Silver Score", title="Punteggio Argenti:"),
             alt.Tooltip("Bronze", title="Punteggio Bronzi:")]
).properties(
    title=f"Medagliere olimpico per punteggio totale di medaglie vinte - Anno: {anno_selez}"
)

st.altair_chart(chart, use_container_width=True)
st.altair_chart(med_values, use_container_width=True)

####################################################################
st.header("Focus su USA, Cina, Italia, Australia, Brasile e Kenya")
nazioni = ["Italy", "United States", "Brazil", "Kenya", "Australia", "China"]
df_filtered = df_olimpiadi.filter(pl.col("Country_Name").is_in(nazioni))

chart3 = alt.Chart(df_filtered).mark_line(point=True).encode(
    x=alt.X("Year", title="Anno"),
    y=alt.Y("Medals Score", title="Numero totale di medaglie"),
    color=alt.Color("Country_Name", title="Nazione"),
    tooltip=[alt.Tooltip("Country_Name", title="Paese:"),
             alt.Tooltip("Year", title="Anno:"),
             alt.Tooltip("Medals Score", title="Totale Punteggio:"),
             alt.Tooltip("Gold Score", title="Punteggio Ori:"),
             alt.Tooltip("Silver Score", title="Punteggio Argenti:"),
             alt.Tooltip("Bronze", title="Punteggio Bronzi:")]
).properties(
    title="Andamento del medagliere nel tempo per 6 paesi"
).interactive()

st.altair_chart(chart3, use_container_width=True)

df_pop = (
    pl.read_csv("Popolazione_mondiale_1960-2024.csv", skip_rows=4)
    .unpivot(
        index=["Country Name"],
        on=[str(y) for y in range(1960, 2025)],
        variable_name="Year",
        value_name="Population"
    )
    .with_columns(
        pl.col("Population").cast(pl.Int64),
        pl.col("Year").cast(pl.Int32)
    )
    
    .sort("Country Name")
    .filter(pl.col("Country Name").is_in(nazioni),
            pl.col("Year")%4 == 0
            )
)
pop1960 = (
    df_pop.filter(pl.col("Year") == 1960)
          .select([
              pl.col("Country Name"),
              pl.col("Population").alias("Popolaz 1960")
          ])
)
df_pop = (
    df_pop.join(pop1960, on="Country Name", how="left")
   .with_columns(
    (((pl.col("Population") - pl.col("Popolaz 1960")) / pl.col("Popolaz 1960")) * 100).round(2).alias("Perc Growth Base")
   )
)

chart4 = alt.Chart(df_pop).mark_line(point=True).encode(
    x=alt.X("Year", title="Anno"),
    y=alt.Y("Perc Growth Base", title="Crescita Percentuale"),
    color=alt.Color("Country Name", title="Nazione"),
    tooltip=[alt.Tooltip("Country Name", title="Paese:"),
             alt.Tooltip("Year", title="Anno:"),
             alt.Tooltip("Population", title="Popolazione:"),
             alt.Tooltip("Perc Growth Base", title="Crescita (%) rispetto al 1960:")]
).properties(
    title="Crescita demografica percentuale rispetto al 1960"
).interactive()

st.altair_chart(chart4, use_container_width=True)

df_GDP = (
    pl.read_csv("GDP_mondiale_1960-2023.csv", ignore_errors=True)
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
    (((pl.col("GDP per bilion") - pl.col("GDP 1960")) / pl.col("GDP 1960")) * 100).round(2).alias("Perc Growth GDP Base")
   )
)

chart5 = alt.Chart(df_GDP).mark_line(point=True).encode(
    x=alt.X("Year", title="Anno"),
    y=alt.Y("Perc Growth GDP Base", title="Crescita GDP Percentuale (in miliardi di $)"),
    color=alt.Color("Country Name", title="Nazione"),
    tooltip=[alt.Tooltip("Country Name", title="Paese:"),
             alt.Tooltip("Year", title="Anno:"),
             alt.Tooltip("GDP per bilion", title="GDP (in miliardi di $):"),
             alt.Tooltip("Perc Growth GDP Base", title="Crescita GDP (%) rispetto al 1960:")]
).properties(
    title="Crescita economica percentuale rispetto al 1960"
).interactive()

st.altair_chart(chart5, use_container_width=True)