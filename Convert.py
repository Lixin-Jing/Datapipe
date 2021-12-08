import os
import time
import numpy as np
import pandas as pd
import  matplotlib.pyplot as plt


def AutomatischConvert(path0):  # Überprüfen, Mappe oder normale Dokument und Umwandeln

    for root, dirs, files in os.walk(path0, topdown=False):
        for name in files:
            newpath = os.path.join(root, name)
            Convert(newpath)


def Convert(path):  # Funktion von Umwandlung

    files = open(path)
    file_name = os.path.splitext(files)[0]  # Name und Type trennen
    file_type = os.path.splitext(files)[1]

    if file_type == (".txt" or ".FPV"):

        DataList = []
        for line in files:
            for value in line.split():
                DataList.append(value)  # Alle Werte in List Speichern

        NewArray = np.array(DataList)  # Im Array umwandeln

        NewArray1 = NewArray.reshape(-1, 6)
        # Graph Zeichnen
        x = NewArray1[:, 0]
        y = NewArray1[:, 1]
        plt.plot(x, y, linewidth=2.0, color='r')
        plt.xlabel("Airway Flow[l/s]")
        plt.ylabel("Real pressure[cmH20]")

        NewData1 = pd.DataFrame(NewArray1)
       
        NewData2 = NewData1.replace(np.nan,'',regex=True) #Ersetzen NaN mit ''
        NewData2.columns = ['Airway flow[l/s]', 'Real pressure[cmH2O]', 'CO2-conc.[Volt]',
                       'ext.flow[l/st]', 'rel.Lungvol.[Volt]', 'Triggersignal(Insp./Exsp.)']  # VariabelsName
        date = time.strftime("%Y_%m_%d", time.locationtime())
        newname = date + "_" + file_name + "_" + file_type + ".csv"  # Name: Date_Rampe1_fpv.csv
        NewData2.to_csv(newname, index=False)

        files.close()

    elif file_type == (".dta" or ".DTA"):




         DataList = []
         for line in files:
            for value in line.split():
                DataList.append(value)

         NewArray = np.array(DataList)
         NewArray1 = NewArray.reshape(-1, 20)
         # Wert bearbeiten
         NewArray1[:,0] = NewArray1[:,0]*20
         NewArray1[:,4] = NewArray1[:,4]*100
         NewArray1[:,5] = NewArray1[:,5]/5
         NewArray1[:,9] = NewArray1[:,9]/10
         NewArray1[:,10] = NewArray1[:,10]/10
         NewData1 = pd.DataFrame(NewArray1)
         NewData2 = NewData1.replace(np.nan,'',regex=True)

         NewData2.columns = ['Time Const.[sec]', 'Resistance[cmH2O s/l]', 'Compliance[ml/cmH2O]', 'Delta P [cmH2O]',
                       'max. Flow [l/s]', 'PaO2[mmHg]', 'PaCO2[mmHg]', 'PIP[cmH2O]', 'PEEP [cmH2O]',
                       ' Ex.Tidalv.[ml]', 'In. Tidalv. [ml]', 'Resp. Rate[b/min]', 'Index', 'etCO2 [%]',
                       'max. Vol. [V]',
                       'min. Vol. [V]', 'PaCO2 venous [mmHg]', 'PaO2 venous [mmHg]', 'I/E-Ratio [%]',
                       'MABP [mmHg]']
         date = time.strftime("%Y_%m_%d", time.localtime())
         newname = date + "_" + file_name + "_" + file_type + ".csv"
         NewData2.to_csv(newname, index=False)

         files.close()

    else:
        print("No more Files!")

