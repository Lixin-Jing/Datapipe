import os
import string
import numpy as np
import pandas as pd
import matplotlib.pyplot as plt


def AutomatischPlot(path0):#Einlesen die CSV-Daten
   for files in os.listdir(path0):#Für alle CSV Dokument in gegeben Mappe
       newpath = os.path.join(path0, files)
       basename =os.path.basename(newpath)#Einlesen das Name von CSV Dokument
       os.mkdir(os.path.join("/Users/jinglixin/Desktop/Datapipe/data/Graph",basename))#neue Mappe mit Name von CSV erstellen
       os.chdir(os.path.join("/Users/jinglixin/Desktop/Datapipe/data/Graph",basename))
       CsvData = pd.read_csv(newpath)#Einlesen von CSV
       for Colunms in CsvData.columns:#Zeichnen jede Variable

           x = CsvData[Colunms]  # Einlesen der VariabelsName
           plt.xlabel("Samples")
           plt.title(Colunms)
           plt.plot(x, linewidth=2.0, color='b')
           plt.savefig(Colunms+".jpg")
           plt.close()

#Beispiel
AutomatischPlot("/Users/jinglixin/Desktop/Datapipe/data/CSV")









