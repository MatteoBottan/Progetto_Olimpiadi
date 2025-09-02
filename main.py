import streamlit as st
import polars as pl
import altair as alt

# Formattiamo la pagina con il nome, l'icona e ampliando i bordi
st.set_page_config(page_title="Olimpiadi", page_icon="Olimpiade.png", layout="wide")






#######################################################################################################################################
### Titolo
st.title(":red[ANALISI DELL'ANDAMENTO OLIMPICO E IL LEGAME CON FATTORI ECONOMICI E DEMOGRAFICI]")

## Introduzione
# Formattiamo il testo con HTML e CSS
st.markdown("""
            <style>
            .box {
            border: 1px solid;
            border-color: orange;
            padding: 15px;
            border-radius: 8px;
            font-size: 16px;
            }
            .box a {
                text-decoration: none;
            }
            </style>
""", unsafe_allow_html=True) # Abilitiamo l'HTML per formattare il testo

# Introduzione e indice
st.markdown("""
            <div class="box">

            In questa breve analisi, andremo a esaminare **<a style="color: sandybrown">se il medagliere olimpico è influenzato da fattori economici e demografici</a>**, 
            come il **<a style="color: sandybrown">GDP</a>** e la **<a style="color: sandybrown">popolazione</a>** di un paese e quindi, se è possibile capire lo **<a style="color: sandybrown">stato di salute di un paese</a>** attraverso i suoi **<a style="color: sandybrown">risultati olimpici</a>**.\n
            
            Per fare ciò, analizzeremo i dati delle **<a style="color:sandybrown">Olimpiadi</a>** dal **<a style="color:sandybrown">1896</a>** al **<a style="color:sandybrown">2024</a>**, confrontando le medaglie vinte da alcuni paesi con il loro **<a style="color:sandybrown">GDP</a>** e la loro **<a style="color:sandybrown">popolazione</a>**.<br>
            
            **<a style="color: red">L'analisi è suddivisa in 4 parti principali</a>**:
            1. **<a href="#top-10-del-medagliere-olimpico-per-edizione" style="color:orange">Top 10 del medagliere olimpico per edizione</a>**: Analizzeremo il **medagliere olimpico per ogni edizione**, mostrando i **primi 10 paesi** per numero di **medaglie vinte**.<br>
            2. **<a href="#focus-su-usa-cina-gran-bretagna-australia-brasile-e-kenya" style="color:orange">Focus su USA, Cina, Gran Bretagna, Australia, Brasile e Kenya</a>**: Porteremo il **focus su 6 paesi**, analizzando l'**andamento olimpico**, **demografico** ed **economico**.<br>
            3. **<a href="#intrecciamo-i-dati" style="color:orange">Intrecciamo i dati</a>**: Uniremo i dati per vedere l'**efficienza olimpica** in relazione alla **popolazione** e al **GDP** di ogni paese.<br>
            4. **<a href="#top10-vs-resto-del-mondo" style="color:orange">Top10 VS Resto del Mondo</a>**: Allargheremo il **focus ai primi 10 paesi** per medaglie vinte, confrontandoli con il **resto del mondo**.<br>
            ***:grey[Nota: in caso di bug grafici, riaggiornare la pagina]***
            </div>
            <br>
""",unsafe_allow_html=True) # Abilitiamo l'HTML per formattare il testo

#######################################################################################################################################






#######################################################################################################################################
### Top 10 del medagliere olimpico per edizione
st.header("***:orange[Top 10 del medagliere olimpico per edizione]***", divider="red")
st.markdown("""
            <div class="box">

            In questa sezione, oltre fare delle **<a style="color:sandybrown">prime analisi</a>**, esamineremo anche **<a style="color:sandybrown">vari tipi di indice</a>**:
            come il **<a style="color:sandybrown">numero totale di medaglie vinte da ogni paese</a>**, il **<a style="color:sandybrown">punteggio totale delle medaglie vinte</a>** e
            la **<a style="color:sandybrown">percentuale di medaglie vinte da ogni paese</a>**.
            </div>
""", unsafe_allow_html=True) # Abilitiamo l'HTML per formattare il testo

### Dataset "Country_Medals.csv"
## Preprocessing
# Creiamo il dataset "df_olimpiadi" e lo sistemiamo
df_olimpiadi = (
    # Leggo il file csv
    pl.read_csv("Country_Medals.csv")   # Leggiamo il file .csv
    .rename({"Country_Name": "Country Name"})   # Rinomiamo per semplicità la colonna "Country_Name" in "Country Name"
    .drop("Country_Code", "Host_city", "Host_country")  # Eliminiamo le colonne che non ci servono
    .sort(pl.col("Year"))   # Riordiniamo il dataset per anno, in ordine crescente 
    # Creiamo 4 nuove colonne: - "Total Medals" calcola il conteggio delle medaglie di ogni nazione, per ogni edizione
    #                          - "Gold Score" serve per la visualizzazione grafica del punteggio degli ori
    #                          - "Silver Score" serve per la visualizzazione grafica del punteggio degli argenti
    #                          - "Medals Score" calcola il punteggio totale delle medaglie di ogni nazione, per ogni edizione

    .with_columns((pl.col("Gold") + pl.col("Silver") + pl.col("Bronze")).alias("Total Medals"),
                  (3*pl.col("Gold")).alias("Gold Score"),
                  (2*pl.col("Silver")).alias("Silver Score"),
                  (4*pl.col("Gold") + 2*pl.col("Silver") + pl.col("Bronze")).alias("Medals Score"),
                  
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
anno_selez = st.slider(
    help="Edizioni 1916, 1940, 1944, non disputate a causa delle guerre mondiali",
    label="**:grey[Seleziona anno]**",    # Titolo
    min_value=min(anni),    # Valore di partenza
    max_value=max(anni),    # Valore finale
    step=4  # Step ogni 4 anni
)  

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
            text=f"Punteggio totale delle medaglie vinte - Anno: {anno_selez}",    # Creiamo il titolo
            fontSize=18,
            subtitle="Punteggio: Oro - 4pt; Argento - 2pt; Bronzo - 1pt", # Creiamo il sottotitolo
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
    ## Dominazione (% di medaglie vinte sul totale)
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

    st.markdown("""
                <div class="box">

                A differenza del **<a style="color: sandybrown">regolamento del medagliere olimpico ufficiale</a>**, dove si priorizza il **<a style="color: sandybrown">valore della medaglia</a>** 
                (es. 2024: **Gran Bretagna 65 medaglie con 14 ori**; **Giappone 45 medaglie con 20 ori**; Classifica finale: **Giappone 3°**, **Gran Bretagna 7°**),
                il **<a style="color: sandybrown">primo grafico</a>** utilizza un indice puramente assoluto, dove si tiene conto solo del **<a style="color: sandybrown">numero di medaglie vinte</a>** da ogni paese.
                Il **<a style="color: sandybrown">secondo grafico</a>**, invece, utlizza un indice più meritocratico, dove si tiene conto del **<a style="color: sandybrown">valore delle medaglie vinte</a>** da ogni paese.
                Il **<a style="color: sandybrown">terzo grafico</a>**, infine, utilizza un indice puramente relativo, dove si tiene conto della **<a style="color: sandybrown">percentuale di medaglie vinte</a>** da ogni paese.\n
                Da questi primi 3 grafici possiamo già notare **<a style="color: red">diversi trend</a>** interessanti:
                - **<a style="color: orange">La costante dominazione degli Stati Uniti</a>**.
                - **<a style="color: orange">La crescita della Cina</a>** (e in generale dei **paesi asiatici**), dal **1988** in poi.
                - **<a style="color: orange">Il periodo della guerra fredda</a>**, dove la **Russia** (all'epoca **Unione Sovietica**) e gli **Stati Uniti** si contendevano il primato olimpico.
                - **<a style="color: orange">Il periodo nazi-fascita</a>**, dove l'**Italia** (picco nel 1932) e la **Germania** (picco nel 1936) hanno ottenuto i loro migliori posizionamenti olimpici.
                - **<a style="color: orange">I picchi di performance dei paesi ospitanti</a>** (es. **Australia 2000**, **Cina 2008**, **Gran Bretagna 2012**, **Giappone 2020** etc...).
                - **<a style="color: orange">Le due germanie che seguono lo stesso trend olimpico della Russia e degli Stati Uniti</a>** (Edizioni 1964-1988).
                - **<a style="color: orange">La maggiore distribuzione delle medaglie</a>** a partire dalla fine della guerra fredda.\n
                Già da questi primi grafici, quindi, possiamo vedere come **<a style="color: sandybrown">l'andamento olimpico dei paesi rappresenti un buon indicatore dello stato politico, sociale e culturale del mondo</a>**.
                </div>
                <br>
    """, unsafe_allow_html=True) # Abilitiamo l'HTML per formattare il testo
#######################################################################################################################################






#######################################################################################################################################
### Focus su USA, Cina, Italia, Australia, Brasile e Kenya
st.header("***:orange[Focus su USA, Cina, Gran Bretagna, Australia, Brasile e Kenya]***", divider="red")
st.markdown("""
            <div class="box">

            In questa sezione, ci concentreremo su i **<a style="color:sandybrown">6 paesi più rappresentativi (a livello olimpico) di ogni continente</a>**, per provare a 
            capire se esiste un **<a style="color:sandybrown">legame</a>** tra il loro **<a style="color:sandybrown">andamento olimpico</a>** e i **<a style="color:sandybrown">fattori economici</a>** e **<a style="color:sandybrown">demografici</a>**.<br>
            Analizzeremo quindi la **<a style="color:sandybrown">distribuzione delle medaglie vinte</a>** da questi paesi, la loro **<a style="color:sandybrown">crescita demografica</a>** e la loro **<a style="color:sandybrown">crescita economica</a>**.
            </div>
""", unsafe_allow_html=True) # Abilitiamo l'HTML per formattare il testo

## Filtriamo le 6 nazioni d'interesse
nazioni = ["United States", "China", "Great Britain", "Australia", "Brazil", "Kenya"]   # Creiamo una lista con i nomi delle nazioni che ci interessano
naz_selez = st.multiselect(
    "**:grey[Seleziona i paesi da visualizzare]**",
    options=nazioni,
    default=nazioni
)

# Creiamo un nuovo dataset "df_filtered" contenente solo i valori delle nazioni scelte
df_filtered = (df_olimpiadi
               .filter(pl.col("Country Name").is_in(naz_selez))
               .filter(pl.col("Year") >= 1960)  # Prendiamo solo gli anni dal 1960 in poi per allinearci con gli altri dataset
               .with_columns(   # Ricreaiamo la colonna "Etichetta" per le etichette del grafico
               (pl.col("Perc Medals Share").cast(pl.Utf8) + "%").alias("Etichetta")
               )
)

### Grafico 4
## Serie storica del punteggio totale di medaglie vinte (punti: oro - 3, argento - 2, bronzo - 1)
# Creiamo la base del grafico
# (Per la spiegazione della prima parte del codice del grafico vedi "Grafico 1")
base = alt.Chart(df_filtered).mark_line(point=True).encode(
    x=alt.X("Year", title="Anno", axis=alt.Axis(format="d")),   # Aggiungiamo "(format = "d")" per far interpretare ad Altair l'anno come numero intero senza virgola 
    y=alt.Y("Perc Medals Share", title="(%) Medaglie Vinte"),
    text="Country Name",
    color=alt.Color("Country Name", title="Nazione"),
    tooltip=(alt.Tooltip("Country Name", title="Paese:"),
             alt.Tooltip("Year", title="Anno:"),
             alt.Tooltip("Total Medals", title="Medaglie vinte:"),
             alt.Tooltip("Total Medals per Year", title="Medaglie totali:"),
             alt.Tooltip("Etichetta", title="(%) di medaglie sul totale:"))
).properties(
    title = alt.Title(
        text="Distribuzione delle medaglie vinte",
        subtitle="Trascina e zoomma con il mouse per muoverti nel grafico",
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
    x=alt.datum(1960)
)
y_axis_line = alt.Chart(last_points).mark_rule(color="white", strokeWidth=2).encode(
    y=alt.datum(0)
)

# Sovrapponiamo la base, le etichette e i due assi
chart4 = base + text + x_axis_line + y_axis_line
st.altair_chart(chart4, use_container_width=True)   # Stampiamo il grafico a video

st.markdown("""
            <div class="box">

            **<a style="color: red">Selezionando tutti i paesi</a>**, notiamo come dal **<a style="color:sandybrown">1988</a>** in poi, la **<a style="color:sandybrown">distribuzione delle medaglie</a>** sia molto più **<a style="color:sandybrown">equilibrata</a>**, questo è dovuto principalmente a **<a style="color:sandybrown">4 fattori</a>**:
            
            - **<a style="color: orange">La fine della guerra fredda</a>**: durante questo periodo **Russia** e **USA** dominavano le olimpiadi, spesso anche con boicottaggi (vedi **Mosca 1980** e **Los Angeles 1984**).
            - **<a style="color: orange">I maggiori investimenti nello sport da parte dei paesi asiatici</a>**: **Cina**, **Giappone**, **Corea del Sud** etc... investirono molto nello sport.
            - **<a style="color: orange">La globalizzazione dello sport</a>**: la diffusione delle tecnologie, metodi di allenamento e molto altro, hanno migliorato le performance di tutti i paesi, non solo quelli più ricchi.
            - **<a style="color: orange">L'aumento del numero di medaglie complessivo</a>**: l'aumento del numero di medaglie (es. **1988: 739; 2024: 1044**) ha complicato la dominazione di pochi paesi.
            </div>
            <br>
""", unsafe_allow_html=True) # Abilitiamo l'HTML per formattare il testo

st.markdown("""
            <div class="box">

            **<a style="color: red">Selezionando i singoli paesi</a>**, invece, possiamo **<a style="color:sandybrown">notare</a>** come:
            
            - <a style="color: orange"> **Stati Uniti**</a>: dopo il **calo** del **13&#37;** dal **1984** al **1988** **<a style="color: sandybrown">(fine guerra fredda)</a>**, si sono **stabilizzati** sul **12&#37;** circa **<a style="color: sandybrown">(concorrenza globale)</a>**.
            - <a style="color: orange">**Cina**</a>: **trend in costante crescita**, specialmente dal **1988** in poi **<a style="color: sandybrown">(enormi investimenti nello sport)</a>**, con un picco del **10&#37;** circa nel **2008** **<a style="color: sandybrown">(paese ospitante)</a>**.
            - <a style="color: orange">**Gran Bretagna**</a>: dopo un **calo** dal **1984** al **1996** del **4&#37;** circa **<a style="color: sandybrown">(mancanza di fondi e infrastrutture)</a>**, il **trend è in costante crescita** **<a style="color: sandybrown">(grossi investimenti in vista di Londra 2012)</a>**, con un picco del **7&#37;** circa nel **2012** **<a style="color: sandybrown">(paese ospitante)</a>**.
            - <a style="color: orange">**Australia**</a>: **trend altalenante**; dal **1988** al **2000 il trend è in crescita** **<a style="color: sandybrown">(grossi investimenti nello sport in vista di Sydney 2000)</a>**, con un picco del **6&#37;** circa nel **2000** **<a style="color: sandybrown">(paese ospitante)</a>**.
            Successivamente, ha avuto una **fase di calo** dal **2000** al **2016** **<a style="color: sandybrown">(calo investimenti nel 2008 e fine "generazione d'oro")</a>**, per poi riprendersi fino ad oggi **<a style="color: sandybrown">(aumento investimenti in vista di Brisbane 2032)</a>**, dove ha registrato un **5&#37;** circa a Parigi 2024. 
            - <a style="color: orange">**Brasile**</a>: **trend in leggero aumento**, specialmente dal **2004** in poi **<a style="color: sandybrown">(investimenti in vista di Rio 2016)</a>**, con un picco del **2&#37;** circa nel **2016** **<a style="color: sandybrown">(paese ospitante)</a>**.
            - <a style="color: orange">**Kenya**</a>: **trend costante**; non sembra essere influenzata da fattori esterni, questo dovuto dal fatto che ha un andamento olimpico molto "specializzato" **<a style="color: sandybrown">(costante successo nelle corse di resistenza)</a>**.
            </div>
            <br>
""", unsafe_allow_html=True) # Abilitiamo l'HTML per formattare il testo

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
        pl.col("Year").cast(pl.Int32),   # I valori degli anni sono piccoli, quindi usiamo un Int32
        (pl.col("Country Name").replace("United Kingdom", "Great Britain"))   # Rinominiamo la colonna "Country Name" per semplificare i valori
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
    x=alt.X("Year", title="Anno", axis=alt.Axis(format="d")),
    y=alt.Y("Perc Growth Base", title="Crescita Percentuale"),
    color=alt.Color("Country Name", title="Nazione", legend=None),
    tooltip=(alt.Tooltip("Country Name", title="Paese:"),
             alt.Tooltip("Year", title="Anno:"),
             alt.Tooltip("Population", title="Popolazione:"),
             alt.Tooltip("Etichetta", title="Crescita (%) rispetto al 1960:"))
).properties(
    title=alt.Title(
        "Andamento demografico percentuale rispetto al 1960",
        fontSize=18,
        subtitle="Trascina e zoomma con il mouse per muoverti nel grafico",
        subtitleColor="gray",   
        subtitleFontStyle="italic"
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
    x=alt.X("Year", title="Anno", axis=alt.Axis(format="d")),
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
    .with_columns(
        (pl.col("GDP") / 1E9).round(2).alias("GDP per bilion"),
        (pl.col("Country Name").replace("United Kingdom", "Great Britain")))   # Creiamo una nuova colonna per semplificare i valori dei vari GDP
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

# Inseriamo la colonna appena creata nel dataset "df_GDP"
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
    x=alt.X("Year", title="Anno", axis=alt.Axis(format="d")),
    y=alt.Y("Perc Growth GDP Base", title="Crescita GDP Percentuale (in miliardi di $)"),
    color=alt.Color("Country Name", title="Nazione"),
    tooltip=(alt.Tooltip("Country Name", title="Paese:"),
             alt.Tooltip("Year", title="Anno:"),
             alt.Tooltip("GDP per bilion", title="GDP (in miliardi di $):"),
             alt.Tooltip("Etichetta", title="Crescita GDP (%) rispetto al 1960:"))
).properties(
    title=alt.Title(
        "Crescita economica percentuale rispetto al 1960",         
        fontSize=18,
        subtitle="Trascina e zoomma con il mouse per muoverti nel grafico",
        subtitleColor="gray",   
        subtitleFontStyle="italic"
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

st.markdown("""
            <div class="box">
            
            **<a style="color:red">Da questi due grafici</a>** notiamo che **<a style="color:sandybrown">non c'è una così evidente correlazione</a>** tra la crescita **<a style="color:sandybrown">demografica/economica</a>** e **<a style="color:sandybrown">l'andamento olimpico</a>**.
            Alcune cose descritte nel paragrafo precendente possiamo però confermarle:
            - **<a style="color: orange">L'esponenziale crescita economica della Cina</a>**: ha sicuramente portato un maggiore flusso di denaro nel mondo dello sport.
            - **<a style="color: orange">L'effetto della globalizzazione</a>**: i paesi che sono cresciuti di più economicamente sono quelli fuori dalla sfera euro-americana e questo ha comportato una maggiore distribuzione delle medaglie.
            - **<a style="color: orange">L'andamento stazionario del Kenya</a>**: nonostante una fortissima crescita demografica ed economica, il Kenya non mostra correlazioni significative.
            <br>
            </div>
""", unsafe_allow_html=True) # Abilitiamo l'HTML per formattare il testo
st.markdown("\n")
#######################################################################################################################################






#######################################################################################################################################
### Medaglie per numero di abitanti e per GDP
st.header("***:orange[Intrecciamo i dati]***", divider="red")
st.markdown("""
            <div class="box">
            
            In questa sezione, uniremo tutti i dati e andremo a analizzare dei grafici creati con **<a style="color:sandybrown">indici puramente relativi</a>**,
            come il **<a style="color:sandybrown">numero di medaglie ogni milione di abitanti</a>** e il **<a style="color:sandybrown">numero di medaglie ogni 100 miliardi di GDP</a>**.
            </div>
""", unsafe_allow_html=True) # Abilitiamo l'HTML per formattare il testo
st.markdown("\n")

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
    .drop("Popolaz 1960", "GDP 1960", "Perc Growth Base", "Perc Growth GDP Base", "GDP per bilion", "Etichetta", "Etichetta_right")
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

#df_final  # (Togliere il commento per vedere il nuovo dataset)

### Grafico 7
## Percentuale di medaglie vinte ogni milione di abitanti
# (Per spiegazione codice vedi "Grafico 4")
base = alt.Chart(df_final).mark_line(point=True).encode(
    x=alt.X("Year", title="Anno", axis=alt.Axis(format="d")),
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
        subtitle=("(Medaglie vinte / abitanti) x 1.000.000", "Trascina e zoomma con il mouse per muoverti nel grafico"),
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
    x=alt.X("Year", title="Anno", axis=alt.Axis(format="d")),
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
    x=alt.X("Year", title="Anno", axis=alt.Axis(format="d")),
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
        subtitle=("(Medaglie vinte / GDP) x 100.000.000.000", "Trascina e zoomma con il mouse per muoverti nel grafico"),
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

st.markdown("""
            <div class="box">

            **<a style="color: red">Il primo grafico</a>** ci fa notare ancora meglio gli **<a style="color:sandybrown">andamenti olimpici</a>** (specialmente di **Australia** e **Gran Bretagna**) descritti nel capitolo **<a href="#focus-su-usa-cina-gran-bretagna-australia-brasile-e-kenya" style="color:sandybrown">Focus su USA, Cina, Gran Bretagna, Australia, Brasile e Kenya</a>**,
            nella sezione **"Singoli paesi"</a>**, dove analizziamo i vari trend.\n

            Vediamo infatti, come il **<a style="color:sandybrown">trend dell'Australia sia molto altalenante</a>**, dovuto a **<a style="color:sandybrown">cali di investimenti</a>** in certi periodi,
            e, viceversa, di **<a style="color:sandybrown">aumenti di investimenti</a>** nei **<a style="color:sandybrown">periodi pre-sede olimpica<a/>** (**Sydney 2000** e **Brisbane 2032**), il **<a style="color:sandybrown">trend della Gran Bretagna</a>**, **<a style="color:sandybrown">dopo un periodo di calo</a>**
            a cavallo degli **<a style="color:sandybrown">anni '80 e '90</a>**, sia in **<a style="color:sandybrown">costante crescita</a>** ed infine, un'ulteriore conferma dell'**<a style="color:sandybrown">indipendenza da fattori demografici ed economici da parte del Kenya</a>**.\n

            Concludiamo dicendo che questo grafico bisogna prenderlo con cautela: **<a style="color:sandybrown">è molto utile se utilizzato con paesi con un numero di abitanti simile</a>** (es. **Australia** - **Gran Bretagna** - **Kenya**, oppure **USA** - **Brasile**),
            altrimenti diventa totalmente inutile;  questo perché il **<a style="color:sandybrown">numero di atleti in gara segue vari criteri</a>**
            come: **<a style="color:sandybrown">qualificazioni sportive, budget e logistica del comitato olimpico del paese, politica sportiva interna etc...</a>** E' chiaro quindi che **<a style="color:sandybrown">nazioni appartenenti ad una stessa 
            fascia demografica</a>** nella, maggior parte dei casi, **<a style="color:sandybrown">abbiano un numero di atleti in gara simile</a>** e che quindi in quel caso si possano fare dei **<a style="color:sandybrown">confronti e delle analisi corrette</a>**.\n
            
            **<a style="color: red">Il secondo grafico</a>** non è altrettanto interessante... **<a style="color:sandybrown">A parte notare come il Kenya, nonostante il valore economico inferiore agli altri paesi,
            sia costantemente brava a vincere molte medaglie</a>**, vediamo come **<a style="color:sandybrown">tutti i restanti paesi hanno un trend abbastanza simile</a>**.\n

            Possiamo comunque trarre una **<a style="color:sandybrown">conclusione importante</a>**, ovvero che, **<a style="color:sandybrown">un incremento del GDP di un paese (a parte casi di crescita esponenziale, vedi paesi Asiatici) non equivale necessariamente ad un miglior rendimento olimpico</a>**.
            **<a style="color:red">Il punto fondamentale è come un paese decide di utilizzare i suoi soldi</a>**.
            </div>
""", unsafe_allow_html=True) # Abilitiamo l'HTML per formattare il testo
st.markdown("\n")
#######################################################################################################################################






#######################################################################################################################################
### Top10 VS Resto del Mondo
st.header("***:orange[Top10 VS Resto del Mondo]***", divider="red")
st.markdown("""
            <div class="box">
            
            In questa sezione, **<a style="color:sandybrown">allargheremo il focus a due macroaree</a>** per vedere se in questo modo sia possibile vedere una **<a style="color:sandybrown">correlazione tra
            andamento olimpico e fattori demografici/economici</a>**.\n
            **<a style="color:red">Le due macroaree sono</a>**:
            - **<a style="color:orange">I primi 10 paesi della classifica complessiva per numero di medaglie</a>**: **USA**, **Cina**, **Russia**, **Francia**, **Italia**, **Gran Bretagna**, 
            **Germania** (**Germania dell'Est** e **Germania dell'Ovest** nel periodo di divisione), **Giappone**, **Australia** e **Ungheria**.
            - **<a style="color:orange">Il resto del mondo</a>**, dove i principali paesi sono: **Paesi Bassi**, **Canada**, **Corea del Sud**, **Spagna**, **Polonia** etc...
            </div> 
""", unsafe_allow_html=True) # Abilitiamo l'HTML per formattare il testo
st.markdown("\n")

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
    x=alt.X("Year", title="Anno", axis=alt.Axis(format="d")),
    y=alt.Y("Perc Top10 - Rest of the World", title="(%) Medaglie vinte"),
    color=alt.Color("Top10 VS Rest of the World", title="Legenda:", scale=alt.Scale(range=("orange", "red"))),
    tooltip=(alt.Tooltip("Year", title="Anno:"),
             alt.Tooltip("Medals", title="Medaglie vinte:"),
             alt.Tooltip("Total Medals per Year", title="Medaglie totali:"),
             alt.Tooltip("Etichetta", title="(%) di medaglie vinte:"))
).properties(
    title = alt.Title(
        text="Distribuzione delle medaglie vinte",
        fontSize=18,
        subtitle="Trascina e zoomma con il mouse per muoverti nel grafico",
        subtitleColor="gray",   
        subtitleFontStyle="italic"  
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

st.markdown("""
            <div class="box">
            
            **<a style="color:red">Il grafico</a>** ci mostra in maniera ancora più evidente quanto detto in precedenza, ovvero **<a style="color:sandybrown">l'enorme differenza tra il periodo della guerra fredda</a>** (**1947** - **1991**)
            e **<a style="color:sandybrown">il periodo dopo la sua fine</a>** (**1991** - **presente**). **<a style="color:sandybrown">Dopo il 1988</a>** notiamo come i **<a style="color:sandybrown">Top10 abbiano perso un 15&#37; circa</a>**, e questo nonostante l'enorme aumento
            del numero di medaglie da parte della Cina e del Giappone, altrimenti avremmo visto un cambiamento ancor più grande.\n
            Infine vediamo come **<a style="color:sandybrown">dal 2012 il "Resto del Mondo"</a>** abbia un **<a style="color:sandybrown">trend in leggere crescita</a>**, con un risultato nell'ultima edizione disputata (**Parigi 2024**) del **<a style="color:sandybrown">48,66&#37;</a>**, il più alto registrato dal 1948!
            **<a style="color:sandybrown">La prossima edizione</a>**, quindi, potrebbe essere quella del **<a style="color:sandybrown">sorpasso da parte del "Resto del Mondo"<a/>**.
            </div> 
""", unsafe_allow_html=True) # Abilitiamo l'HTML per formattare il testo
st.markdown("\n")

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
            ((pl.col("Pop Tot Top10") / pl.col("Pop Tot"))*100).round(2).alias("Top10")
        )
        .with_columns(
            (100 - pl.col("Top10")).alias("Rest of the World").round(2)
        ).drop("Pop Tot Top10").sort("Year", descending=True)
)

# Sistemiamo il nostro dataset in formato long (colonne: "Year", "Top10 VS Rest of the World", "Pop Tot", "Percentage")
df_pop_new = df_pop_new.unpivot(
    index=("Year", "Pop Tot"),
    on=("Top10", "Rest of the World"),
    variable_name="Top10 VS Rest of the World",
    value_name="Percentage"
).sort("Year", descending=True).with_columns( 
    (pl.col("Percentage").cast(pl.Utf8) + "%").alias("Etichetta")  
)

### Grafico 10
## Popolazione percentuale negli anni
# (Per spiegazione codice vedi "Grafico 4")
base = alt.Chart(df_pop_new).mark_line(point=True).encode(
    x=alt.X("Year", title="Anno", axis=alt.Axis(format="d")),
    y=alt.Y("Percentage", title="(%) Popolazione"),
    color=alt.Color("Top10 VS Rest of the World", title="Legenda:", scale=alt.Scale(range=("orange", "red"))),
    tooltip=(alt.Tooltip("Year", title="Anno:"),
             alt.Tooltip("Pop Tot", title="Popolazione totale:"),
             alt.Tooltip("Etichetta", title="(%) Popolazione:"))
).properties(
    title = alt.Title(
        text="Suddivisione della popolazione mondiale",
        fontSize=18,
        subtitle="Trascina e zoomma con il mouse per muoverti nel grafico",
        subtitleColor="gray",   
        subtitleFontStyle="italic"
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
## Creiamo un nuovo dataset per la rappresentazione dei dati % sulla suddivisione del GDP
# Codice e spiegazione uguali df_GDP , con la differenza che qui togliamo il filtro relativo ai 6 paesi d'interesse e suddividiamo i paesi nelle 2 macroaree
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
            ((pl.col("GDP Tot Top10") / pl.col("GDP World per Bilion"))*100).round(2).alias("Top10")
        )
        .with_columns(
            (100 - pl.col("Top10")).alias("Rest of the World").round(2)
        ).sort("Year", descending=True)
)

df_GDP_new = df_GDP_new.unpivot(
    index=("Year", "GDP Tot Top10", "GDP World per Bilion"),
    on=("Top10", "Rest of the World"),
    variable_name="Top10 VS Rest of the World",
    value_name="Percentage"
).sort("Year", descending=True).with_columns( 
    (pl.col("Percentage").cast(pl.Utf8) + "%").alias("Etichetta")
)

### Grafico 11
## GDP percentuale negli anni
# (Per spiegazione codice vedi "Grafico 4")
base = alt.Chart(df_GDP_new).mark_line(point=True).encode(
    x=alt.X("Year", title="Anno", axis=alt.Axis(format="d")),
    y=alt.Y("Percentage", title="(%) GDP"),
    color=alt.Color("Top10 VS Rest of the World", title="Legenda:", scale=alt.Scale(range=("orange", "red"))),
    tooltip=((alt.Tooltip("Year", title="Anno:")),
             (alt.Tooltip("GDP World per Bilion", title="GDP Totale (in miliardi di $):")),
             (alt.Tooltip("Etichetta", title="(%) GDP:")))
).properties(
    title = alt.Title(
        text="Distribuzione del GDP mondiale",
        fontSize=18,
        subtitle="Trascina e zoomma con il mouse per muoverti nel grafico",
        subtitleColor="gray",   
        subtitleFontStyle="italic"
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
chart11 = base + text + x_axis_line + y_axis_line + y2_axis_line
chart11

st.markdown("""
            <div class="box">
            
            **<a style="color:red">Questi ultimi 2 grafici</a>** ci raccontano come **<a style="color:sandybrown">i paesi del "Resto del Mondo" continuino a crescere a livello demografico</a>** e sembrerebbe che questa
            differenza aumenti ancor di più nei prossimi anni (grazie soprattutto ai paesi africani in costante aumento, e alla sfera euro-americana in leggero calo).
            **<a style="color:sandybrown">Mentre a livello economico notiamo come la situazione post guerra fredda sembrerebbe aver aumentato il divario</a>** (gonfiato specialmente dalla Cina), che da ormai **<a style="color:sandybrown">32 anni
            è stabile sul 20&#37; circa</a>**.\n

            Quindi possiamo confermare ancora una volta come, anche in questo caso, **<a style="color:sandybrown">i fattori demografici ed economici non influiscano direttamente sull'andamento
            olimpico di un paese, ma ci sono altri fattori molto più importanti</a>**.
            </div> 
""", unsafe_allow_html=True) # Abilitiamo l'HTML per formattare il testo
st.markdown("\n")
#######################################################################################################################################





#######################################################################################################################################
st.header("***:orange[Conclusione]***", divider="red")
st.markdown("""
            <div class="box">

            **<a style="color:red">Questa analisi</a>** ci ha mostrato come **<a style="color:sandybrown">i risultati olimpici di una nazione non siano direttamente proporzionali al suo andamento demografico ed economico</a>**.\n
            **<a style="color:red">Le prestazioni</a>** sembrano piuttosto **<a style="color:sandybrown">influenzate da altri fattori</a>** come:
            - **<a style="color:orange">Fattori culturali</a>**: è il **fattore principale**, un paese può essere più grande o più piccolo, ma **senza una cultura sportiva olimpica è difficile
            ottere grandi risultati**. L'esempio più ecclatante è l'**India**, con quasi **2 mld di abitanti**, ma con appena **41 medaglie complessive**. Altri esempi possono essere
            il **Brasile**, con più di **200 mln di abitanti**, ma con **170 medaglie complessive**, oppure a livello europeo, la **Spagna**, **7° in Europa per numero di abitanti**, ma **12° in Europa
            per numero di medaglie vinte** (dietro a paesi come **Finlandia**, **Polonia**, **Romania** e **Svezia**).
            - **<a style="color:orange">Contesti politici</a>**: è un **fattore molto significativo**, la **situazione politica** di un paese **può portare ad un aumento/peggioramento dei risultati olimpici**. Un esempio è
            il **periodo della guerra fredda**, dove **Russia e USA hanno dominato il medagliere olimpico**, oppure il **periodo nazi-fascista**, dove **Italia e Germania hanno raggiunto
            ottimi piazzamenti nel medagliere complessivo finale**, infine, nell'**ultimo periodo** possiamo registrare il **forte calo della Russia, dovuto ai casi di doping e alla guerra in Ucraina**.
            - **<a style="color:orange">Politiche sportive mirate</a>**: è un **fattore fortemente collegato con il punto precedente**, **politiche sportive mirate hanno portato ad un aumento del rendimento olimpico**. Un esempio, oltre ai già citati
            sopra (**Russia e USA nel periodo della guerra fredda e Italia e Germania nel periodo nazi-fascista**), è l'**Australia**, dove, dopo **Rio 2016** (peggior prestazione recente), il **Comitato Olimpico Australiano e l'Australian Istitute of Sport
            hanno rivisto completamente i programmi di preparazione**, focalizzando le risorse sugli sport con più probabilità di medaglia anziché focalizzarsi sull'ampia partecipazione (strategia **"Winning Edge"**); questo ha portato ad un **miglioramento
            significativo del rendimento olimpico a Tokyo 2020 e Parigi 2024**. 
            - **<a style="color:orange">Investimenti sullo sport</a>**: anche questo è un **fattore importantissimo**, come risultato da quest'analisi, **un aumento del GDP non comporta ad un diretto miglior rendimento olimpico**, 
            quello che è **fondamentale è come vengono investiti i fondi**. **Grandi investimenti sullo sport e sull'infrastrutture sportive hanno portato e portano ad un miglioramento dei risultati olimpici**, l'esempio
            più significativo è quello della **Cina** (e in generale tutti i **paesi asiatici**), dove **dagli anni '80 si è deciso di investire prepotentemente sullo sport e i risultati dal 2000 in poi parlano chiaro**.
            - **<a style="color:orange">Sede olimpica</a>**: è un **fattore da non sottovalutare**, sia per i **risultati nell'edizione di casa** (vedi **Australia** a **Sydney 2000**, **Gran Bretagna** a **Londra 2012**, **Brasile** a **Rio 2016** etc...), 
            sia per i **grandi investimenti precedenti all'edizione di casa**. Notiamo come i **paesi ospitanti tendono a registrare i loro picchi nell'edizione di casa** e, inoltre, come i **risultati precedenti alla propria edizione
            siano sempre in graduale aumento**.\n
            
            **<a style="color:red">Per concludere</a>**, possiamo dire che **<a style="color:red">non esiste un forte legame diretto tra sviluppo demografico/economico e il successo olimpico</a>**, bensì esistono altri fattori (descritti sopra) che influenzano maggiormente
            i risultati. Possiamo però **<a style="color:red">ricavare dall'andamento del medagliere olimpico nelle varie edizioni, lo stato sociale, politico e culturale del mondo</a>**.
            </div> 
""", unsafe_allow_html=True) # Abilitiamo l'HTML per formattare il testo