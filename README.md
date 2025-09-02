# Analisi dell'andamento olimpico e il legame con fattori economici e demografici
## Descrizione del progetto
Con questo progetto vorrei andare ad analizzare l'evoluzione dell'andamento olimpico e il suo legame con fattori demografici ed economici (GDP). Più in particolare, vorrei esaminare questo legame concentrandomi sui 6 paesi più rappresentativi (a livello olimpico) di ogni continente:

I 6 paesi sono:
- Nord America: USA
- Sud America: Brasile
- Europa: Gran Bretagna
- Asia: Cina
- Africa: Kenya
- Oceania: Australia

Inoltre, siccome i risultati non erano soddisfacenti, ho deciso di allargare il focus a due macrocategorie: 
- I primi 10 paesi della classifica complessiva per numero di medaglie: USA, Cina, Russia, Francia, Italia, Gran Bretagna, Germania (Germania dell'Est e Germania dell'Ovest nel periodo di divisione), Giappone, Australia e Ungheria.
- Il resto del mondo, dove i principali paesi sono: Paesi Bassi, Canada, Corea del Sud, Spagna, Polonia etc...

## Struttura del progetto
La cartella principale del progetto è strutturata in questo modo:
- "main.py" --> script principale per visualizzare l'analisi con Streamlit
- "Country_Medals.csv", "GDP_mondiale_1960-2024.csv", "Popolazione_mondiale_1960-2024.csv" --> dataset utilizzati ai fini dell'analisi
- ".venv" --> ambiente virtuale creato tramite uv
- "pyproject.toml", "uv.lock", "python-version" --> configurazioni di progetto e dipendenze
- "README.md" --> file contenente la descrizione del progetto e altre informazioni
- "Olimpiade.png" --> immagine utlizzata come icona della pagina web (favicon)

## Descrizione dei dati
I dataset sono stati presi dai seguenti link:
- **Country_Medals.csv**: https://www.kaggle.com/datasets/ramontanoeiro/summer-olympic-medals-1986-2020
- **Popolazione_mondiale_1960-2024.csv**: https://data.worldbank.org/indicator/SP.POP.TOTL
- **GDP_mondiale_1960-2024.csv**: https://ourworldindata.org/grapher/gdp-worldbank-constant-usd

### Dataset "Country_Medals.csv"
Il dataset contiene i dati di tutti i medaglieri, suddivisi per oro, argento e bronzo, di tutte le edizioni delle olimpiadi (con tanto di paese e città ospitante). Siccome gli ultimi dati disponibili risalivano all'edizione di Tokyo 2020, ho dovuto aggiungere a mano l'ultima edizione di Parigi 2024.

La fase di preprocessing l'ho descritta tutta nel codice, qui riassumo le cose principali che ho modificato:
- Ho rimosso 3 colonne: "Country_Code", "Host_City" e "Host_Country".
- Ho aggiunto 7 colonne: "Total Medals", "Gold Score", "Silver Score", "Bronze Score", "Medals Score", "Total Medals per Year" e "Perc Medals Share".
- Ho modificato i nomi di alcune nazioni per semplicità e il nome della colonna "Country_Name" in "Country Name".
Ulteriori modifiche sono commentate nel codice.

### Dataset "Popolazione_mondiale_1960-2024.csv"
Il dataset contiene tutti i dati del numero totale degli abitanti di ogni paese dal 1960 al 2024. E' in formato "wide" ed ha come colonne, oltre al nome e codice del paese, tutti gli anni, quindi il primo passo è stato quello di portarlo in formato "tidy", con una colonna "Year" che raggruppa tutti gli anni.

Come nel dataset "Country_Medals.csv", la fase di preprocessing l'ho descritta tutta nel codice e qui riassumo le cose principali che ho modificato:
- Ho reso tidy il dataset usando come colonna pivot la colonna "Country Name" ed ho creato 2 colonne: "Year" che contiene gli anni dal 1960 al 2024 ripetuti per ogni nazione e "Population" che contiene i dati del numero di abitanti di ogni nazione e anno.
- Ho messo un filtro per selezionare le 6 nazioni da analizzare ed ho inoltre diviso per 4 il numero degli anni così da avere solo i dati relativi agli anni delle edizioni olimpiche.
- Ho creato 2 colonne: "Popolaz 1960" che contiene le popolazioni relative all'anno 1960 di ogni nazione e "Perc Growth Base" che contiene la crescita demografica percentuale, per ogni paese, rispetto alla propria popolazione del 1960.
Ulteriori modifiche sono commentate nel codice.

### Dataset "GDP_mondiale_1960-2024.csv"
Il dataset contiene tutti i dati del GDP annuo di ogni nazione, dal 1960 al 2024. E' già in formato "tidy", ha come colonne il nome e il codice del paese, gli anni dal 1960 al 2024 ripetuti per ogni nazione e il GDP annuo, calcolato in dollari, ripetuto per ogni nazione.

Come nei due precedenti dataset, la fase di preprocessing l'ho descritta tutta nel codice e qui riassumo le cose principali che ho modificato:
- Ho rimosso la colonna "Code".
- Ho modificato il nome della colonna "Entity" in "Country Name" e della colonna "GDP (constant 2015 US$)" in "GDP".
- Anche qui ho messo un filtro per selezionare le 6 nazioni da analizzare ed ho inoltre diviso per 4 il numero degli anni così da avere solo i dati relativi agli anni delle edizioni olimpiche.
- Ho aggiunto 3 colonne: "GDP per bilion" che contiene il GDP in miliardi di dollari, "GDP 1960" che contiene i GDP relativi all'anno 1960 di ogni nazione e "Perc Growth GDP Base" che contiene la crescita economica percentuale, per ogni paese, rispetto al proprio GDP del 1960.
Ulteriori modifiche sono commentate nel codice.

### Altro
Nel codice ho creato anche altri dataset (unendo i 3 dataset originali per esempio), oppure ho aggiunto delle colonne per un supporto grafico (come le colonne "Etichetta") e altro ancora... è comunque tutto commentato nel codice.