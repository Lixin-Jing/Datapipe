import os
import time
import numpy as np
import pandas as pd
import  matplotlib.pyplot as plt
import linecache




def AutomatischConvert(path0):  # Überprüfen, Mappe oder normale Dokument und Umwandeln

    for root, dirs, files in os.walk(path0, topdown=False):
        for name in files:
            newpath = os.path.join(root, name)
            Convert(newpath)
           # print(newpath)


def Convert(path):  # Funktion von Umwandlung

    files = open(path)
    base = os.path.basename(path)
    file_name = os.path.splitext(base)[0]
    file_type = os.path.splitext(base)[1]

    if file_type == '.txt' or '.FPV'or'.fpv:

        DataList = []
        for line in files:
            for value in line.split():
                DataList.append(value)  # Alle Werte in List Speichern

        NewArray = np.array(DataList)  # Im Array umwandeln

        NewArray1 = NewArray.reshape(-1, 6)
        # Graph Zeichnen
        x = NewArray1[:, 0]
        y = NewArray1[:, 1]
        plt.plot( y, linewidth=2.0, color='r')
        plt.plot(x, linewidth = 2.0,color ='b')
        plt.xlabel("Samples")
       # plt.ylabel("Real pressure[cmH20]")

        NewData1 = pd.DataFrame(NewArray1)
        NewData2 = NewData1.replace(np.nan,'',regex=True)
        files = open('/Users/jinglixin/Desktop/Datapipe/data/Luepschen2005/Rampe1.dat')

        data = files.readlines()[55:61]
        for i in range(len(data)):
            data[i] = data[i][7:]
        NewData2.columns = data    # VariabelsName

        str = linecache.getline('/Users/jinglixin/Desktop/Datapipe/data/Luepschen2005/Rampe1.dat', 22)
        date = str[0:10]
        Year = date[6:10]
        Month = date[3:5]
        Day = date[0:2]
        newname = Year + Month + Day + "_" + file_name + "_" + file_type + ".csv"
        NewData2.to_csv(newname, index=False)

        files.close()

    elif file_type == '.dta' or '.DTA':
         DataList = []
         for line in files:
            for value in line.split():
                #Datentype Umwandeln
                try:
                    DataList.append(float(value))
                except:
                    DataList.append(value)

         NewArray = np.array(DataList)
         NewArray1 = NewArray.reshape(-1, 20)
         NewData1 = pd.DataFrame(NewArray1)
         NewData2 = NewData1.replace(np.nan,'',regex=True)

         
         NewArray1[:,0] = NewArray1[:,0]*20
         NewArray1[:,4] = NewArray1[:,4]*100
         NewArray1[:,5] = NewArray1[:,5]/5
         NewArray1[:,9] = NewArray1[:,9]/10
         NewArray1[:,10] = NewArray1[:,10]/10
         

         files = open('/Users/jinglixin/Desktop/Datapipe/data/Luepschen2005/Rampe1.dat')
         data = files.readlines()[25:45]
         for Columnus in data:
             Columnus.replace(" ","")
         NewData2.columns = data


         str = linecache.getline('/Users/jinglixin/Desktop/Datapipe/data/Luepschen2005/Rampe1.dat', 22)
         date = str[0:10]
         Year = date[6:10]
         Month = date[3:5]
         Day = date[0:2]
         newname = Year+Month+Day + "_" + file_name + "_" + file_type + ".csv"
         NewData2.to_csv(newname, index=False)

         files.close()

    else:
        print("No more Files!")


AutomatischConvert('/Users/jinglixin/Desktop/Datapipe/data')
