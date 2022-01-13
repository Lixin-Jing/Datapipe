import os
import numpy as np
import pandas as pd
import  matplotlib.pyplot as plt
import linecache
from keras import Sequential
from keras.layers import Conv2D, MaxPooling2D, Dropout, Flatten, Dense



def AutomatischConvert(path0):  # Überprüfen, Mappe oder normale Dokument und Umwandeln

    for root, dirs, files in os.walk(path0, topdown=False):
        for name in files:
            newpath = os.path.join(root, name)
            if newpath[39]=='L': #Luepschen
                files = open(newpath)
                base = os.path.basename(newpath)
                file_name = os.path.splitext(base)[0]
                file_type = os.path.splitext(base)[1]

                if file_type == '.txt' or '.FPV' or 'fpv':

                    DataList = []
                    for line in files:
                        for value in line.split():
                            DataList.append(value)  # Alle Werte in List Speichern

                    NewArray = np.array(DataList)  # Im Array umwandeln

                    NewArray1 = NewArray.reshape(-1, 6)
                    # Graph Zeichnen
                    x = NewArray1[:, 0]
                    y = NewArray1[:, 1]
                    plt.plot(y, linewidth=2.0, color='r')
                    plt.plot(x, linewidth=2.0, color='b')
                    plt.xlabel("Samples")
                    # plt.ylabel("Real pressure[cmH20]")

                    NewData1 = pd.DataFrame(NewArray1)
                    NewData2 = NewData1.replace(np.nan, '', regex=True)

                    files = '/Users/jinglixin/Desktop/Datapipe/data/variableNamesDescriptions.xlsx'
                    Data = pd.read_excel(files, sheet_name='VariableNames')
                    VariableName = []
                    VariableName.append(Data.iloc[25, 0] + " L/min")
                    VariableName.append(Data.iloc[24, 0] + " L/min")
                    VariableName.append(Data.iloc[9, 0] + " mmHg")
                    VariableName.append(Data.iloc[21, 0] + " mL")
                    VariableName.append(Data.iloc[6, 0])
                    NewData2.columns = VariableName  # VariabelsName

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
                            DataList.append(value)

                    NewArray = np.array(DataList)
                    NewArray1 = NewArray.reshape(-1, 20)
                    NewData1 = pd.DataFrame(NewArray1)
                    NewData2 = NewData1.replace(np.nan, '', regex=True)

                    NewArray1[:, 0] = NewArray1[:, 0] * 20
                    NewArray1[:, 4] = NewArray1[:, 4] * 100
                    NewArray1[:, 5] = NewArray1[:, 5] / 5
                    NewArray1[:, 9] = NewArray1[:, 9] / 10
                    NewArray1[:, 10] = NewArray1[:, 10] / 10

                    files1 = '/Users/jinglixin/Desktop/Datapipe/data/variableNamesDescriptions.xlsx'
                    Data = pd.read_excel(files1, sheet_name='VariableNames')
                    Data2 = linecache.getline('/Users/jinglixin/Desktop/Datapipe/data/Luepschen2005/Rampe1.dat', 50)
                    NewData = pd.DataFrame(Data)
                    NameList = []

                    for words in Data2.split():
                        a = np.where(NewData == words)
                        b = int(a[0])
                        NameList.append(NewData.iat[b, 0] + " " + NewData.iat[b, 2])

                    NewData2.columns = NameList  # VariabelsName

                    str = linecache.getline('/Users/jinglixin/Desktop/Datapipe/data/Luepschen2005/Rampe1.dat', 22)
                    date = str[0:10]
                    Year = date[6:10]
                    Month = date[3:5]
                    Day = date[0:2]
                    newname = Year + Month + Day + "_" + file_name + "_" + file_type + ".csv"
                    NewData2.to_csv(newname, index=False)

                    files.close()

                else:
                    print("No more Files!")

            elif newpath[39] == 'R':#Rotterdam
                files = open(newpath)
                base = os.path.basename(newpath)
                file_name = os.path.splitext(base)[0]
                file_type = os.path.splitext(base)[1]

                if file_name[0]== 'k':#if Kommentar, dann weiter
                    continue
                else:#Datendokument
                    if file_type == '.txt' or '.FPV' or 'fpv':

                        DataList = []
                        for line in files:
                            for value in line.split():
                                DataList.append(value)  # Alle Werte in List Speichern

                        NewArray = np.array(DataList)  # Im Array umwandeln

                        NewArray1 = NewArray.reshape(-1, 6)
                        # Graph Zeichnen
                        x = NewArray1[:, 0]
                        y = NewArray1[:, 1]
                        plt.plot(y, linewidth=2.0, color='r')
                        plt.plot(x, linewidth=2.0, color='b')
                        plt.xlabel("Samples")
                        # plt.ylabel("Real pressure[cmH20]")

                        NewData1 = pd.DataFrame(NewArray1)
                        NewData2 = NewData1.replace(np.nan, '', regex=True)

                        files = '/Users/jinglixin/Desktop/Datapipe/data/variableNamesDescriptions.xlsx'
                        Data = pd.read_excel(files, sheet_name='VariableNames')
                        VariableName = []
                        VariableName.append(Data.iloc[25, 0] + " L/min")
                        VariableName.append(Data.iloc[24, 0] + " L/min")
                        VariableName.append(Data.iloc[9, 0] + " mmHg")
                        VariableName.append(Data.iloc[21, 0] + " mL")
                        VariableName.append(Data.iloc[6, 0])
                        NewData2.columns = VariableName  # VariabelsName

                        #Umbenennen mit Time
                        KomPath = os.path.join(newpath, 'kom_' + file_name + file_type)
                        KomDate = linecache.getline(KomPath, 7)

                        Min = KomDate[-3:-1]
                        Hour = KomDate[-6:-4]
                        print(Hour + Min)

                        newname = Hour + Min+ "_" + file_name + "_" + file_type + ".csv"
                        NewData2.to_csv(newname, index=False)

                        files.close()

                    elif file_type == '.dta' or '.DTA':
                        DataList = []
                        for line in files:
                            for value in line.split():
                                DataList.append(value)

                        NewArray = np.array(DataList)
                        NewArray1 = NewArray.reshape(-1, 20)
                        NewData1 = pd.DataFrame(NewArray1)
                        NewData2 = NewData1.replace(np.nan, '', regex=True)

                        NewArray1[:, 0] = NewArray1[:, 0] * 20
                        NewArray1[:, 4] = NewArray1[:, 4] * 100
                        NewArray1[:, 5] = NewArray1[:, 5] / 5
                        NewArray1[:, 9] = NewArray1[:, 9] / 10
                        NewArray1[:, 10] = NewArray1[:, 10] / 10

                        files1 = '/Users/jinglixin/Desktop/Datapipe/data/variableNamesDescriptions.xlsx'
                        Data = pd.read_excel(files1, sheet_name='VariableNames')
                        Data2 = linecache.getline('/Users/jinglixin/Desktop/Datapipe/data/Luepschen2005/Rampe1.dat', 50)
                        NewData = pd.DataFrame(Data)
                        NameList = []

                        for words in Data2.split():
                            a = np.where(NewData == words)
                            b = int(a[0])
                            NameList.append(NewData.iat[b, 0] + " " + NewData.iat[b, 2])

                        NewData2.columns = NameList  # VariabelsName

                        KomPath = os.path.join(newpath, 'kom_' + file_name + file_type)
                        KomDate = linecache.getline(KomPath, 7)

                        Min = KomDate[-3:-1]
                        Hour = KomDate[-6:-4]

                        newname = Hour+Min + "_" + file_name + "_" + file_type + ".csv"
                        NewData2.to_csv(newname, index=False)

                        files.close()

                    else:
                        print("No more Files!")









AutomatischConvert('/Users/jinglixin/Desktop/Datapipe/data/Rotterdam1998/fpv')
