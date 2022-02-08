import os
import numpy as np
import pandas as pd
import  matplotlib.pyplot as plt
import linecache



def AutomatischConvert(path0):  # Überprüfen, Mappe oder normale Dokument und Umwandeln

    for root, dirs, files in os.walk(path0, topdown=False):
        for name in files:
            newpath = os.path.join(root, name)
            if newpath[39]=='L': #Luepschen
                files = open(newpath)
                base = os.path.basename(newpath)
                file_name = os.path.splitext(base)[0]
                file_type = os.path.splitext(base)[1]

                if file_type == '.txt' or file_type=='.FPV' or file_type=='.fpv':#FPV

                    DataList = []
                    for line in files:
                        for value in line.split():
                            DataList.append(float(value))  # Alle Werte in List Speichern

                    NewArray = np.array(DataList)  # Im Array umwandeln

                    NewArray1 = NewArray.reshape(-1, 6)#Anpassen das Matrix
                    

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
                    NewData2.columns = VariableName  # VariabelsName Hinzufuegen

                    str = linecache.getline('/Users/jinglixin/Desktop/Datapipe/data/Luepschen2005/Rampe1.dat', 22)#Einlesen des Datum
                    date = str[0:10]
                    Year = date[6:10]
                    Month = date[3:5]
                    Day = date[0:2]
                    newname = Year + Month + Day + "_" + file_name + "_" + file_type + ".csv"#Umbennen mit neue Name
                    NewData2.to_csv(newname, index=False)#Als CSV speichern



                    files.close()
                
                elif file_type == '.dta' or file_type=='.DTA':
                    DataList = []
                    for line in files:
                        for value in line.split():
                            DataList.append(float(value))

                    NewArray = np.array(DataList)
                    NewArray1 = NewArray.reshape(-1, 20)
                    NewData1 = pd.DataFrame(NewArray1)
                    NewData2 = NewData1.replace(np.nan, '', regex=True)
                    #Skalierung
                    NewArray1[:, 0] = NewArray1[:, 0] * 20
                    NewArray1[:, 4] = NewArray1[:, 4] * 100
                    NewArray1[:, 5] = NewArray1[:, 5] / 5
                    NewArray1[:, 9] = NewArray1[:, 9] / 10
                    NewArray1[:, 10] = NewArray1[:, 10] / 10
                    
                    files1 = '/Users/jinglixin/Desktop/Datapipe/data/variableNamesDescriptions.xlsx'
                    Possiablename = linecache.getline("/Users/jinglixin/Desktop/Datapipe/data/Luepschen2005/Rampe1.dat", 50)
                    Data = pd.read_excel(files1, sheet_name='VariableNames')
                    Dict = []#List des Dictionary 
                    TrueName = []# List des True Name 
                    for i in range(1, 9):#Neue Dictionary erstellen,Possiable Name als key, True Name als value
                        Dict.append(Data[[Data.columns[0], Data.columns[i]]].set_index(Data.columns[i]).to_dict()[Data.columns[0]])

                    for name in Possiablename.split():# Das Possiable name in alle Dictionary suchen 
                        for k in range(0, 8):
                            for key in Dict[k].keys():
                                if name == key:# Falls gefunden, dann hinzufuegen
                                    TrueName.append(Dict[k][key])

                    NewData1.columns = TrueName  # VariabelsName Hinzufuegen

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
                    if file_type == '.txt' or file_type=='.FPV' or file_type=='fpv':

                        DataList = []
                        for line in files:
                            for value in line.split():
                                DataList.append(float(value))  # Alle Werte in List Speichern

                        NewArray = np.array(DataList)  # Im Array umwandeln
                        NewArray1 = NewArray.reshape(-1, 6)
                        NewArray1[:, 0] = NewArray1[:, 0] * 60
                        NewData1 = pd.DataFrame(NewArray1)

                        files = '/Users/jinglixin/Desktop/Datapipe/data/variableNamesDescriptions.xlsx'
                        Data = pd.read_excel(files, sheet_name='VariableNames')
                        VariableName = []
                        VariableName.append(Data.iloc[24, 0] )
                        VariableName.append(Data.iloc[14, 0] )
                        VariableName.append(Data.iloc[9, 0] )
                        VariableName.append(Data.iloc[22, 0] )
                        VariableName.append(Data.iloc[21, 0] )
                        VariableName.append(Data.iloc[6, 0])
                        NewData1.columns = VariableName  # VariabelsName

                        
                        KomPath = os.path.join(newpath, 'kom_' + file_name + file_type)#Kommentar Finden
                        KomDate = linecache.getline(KomPath, 7)#Einlesen des Datum

                        Min = KomDate[-3:-1]
                        Hour = KomDate[-6:-4]


                        newname = Hour + Min+ "_" + file_name + "_" + file_type + ".csv"

                        NewData1.to_csv(os.path.join("/Users/jinglixin/Desktop/Datapipe/data/CSV",newname))

                        files.close()

                    elif file_type == '.ptl' or file_type =='.PTL':
                        DataList = []
                        for line in files:
                            for value in line.split():
                                DataList.append(float(value))

                        NewArray = np.array(DataList)
                        NewArray1 = NewArray.reshape(-1, 13)
                        NewData1 = pd.DataFrame(NewArray1)


                        NewArray1[:, 0] = NewArray1[:, 0] * 20
                        NewArray1[:, 4] = NewArray1[:, 4] * 100
                        NewArray1[:, 5] = NewArray1[:, 5] / 5
                        NewArray1[:, 9] = NewArray1[:, 9] / 10
                        NewArray1[:, 10] = NewArray1[:, 10] / 10

                        files1 = '/Users/jinglixin/Desktop/Datapipe/data/variableNamesDescriptions.xlsx'
                        Possiablename = linecache.getline('/Users/jinglixin/Desktop/Datapipe/data/Rotterdam1998/ptl/kom_T2C01.PTL',32)
                        Data = pd.read_excel(files1, sheet_name='VariableNames')
                        Dict = []
                        TrueName = []
                        for i in range(1, 9):
                            Dict.append(Data[[Data.columns[0], Data.columns[i]]].set_index(Data.columns[i]).to_dict()[
                                            Data.columns[0]])

                        for name in Possiablename.split():
                            for k in range(0, 8):
                                for key in Dict[k].keys():
                                    if name == key:
                                        TrueName.append(Dict[k][key])

                        NewData1.columns = TrueName  # VariabelsName

                        KomPath = os.path.join(newpath, 'kom_' + file_name + file_type)
                        KomDate = linecache.getline(KomPath, 30)

                        Min = KomDate[-3:-1]
                        Hour = KomDate[-6:-4]

                        newname = Hour+Min + "_" + file_name + "_" + file_type + ".csv"

                        NewData1.to_csv(os.path.join("/Users/jinglixin/Desktop/Datapipe/data/CSV",newname))

                        files.close()

                    else:
                        DataList = []
                        for line in files:
                            for value in line.split():
                                DataList.append(float(value))

                        NewArray = np.array(DataList)
                        NewArray1 = NewArray.reshape(-1, 12)
                        NewData1 = pd.DataFrame(NewArray1)

                        files1 = '/Users/jinglixin/Desktop/Datapipe/data/variableNamesDescriptions.xlsx'
                        Possiablename = linecache.getline("/Users/jinglixin/Desktop/Datapipe/data/Rotterdam1998/dta/kom_T2E01.DTA", 24)
                        Data = pd.read_excel(files1, sheet_name='VariableNames')
                        Dict = []
                        TrueName = []
                        for i in range(1, 9):
                            Dict.append(Data[[Data.columns[0], Data.columns[i]]].set_index(Data.columns[i]).to_dict()[
                                            Data.columns[0]])

                        for name in Possiablename.split():
                            for k in range(0, 8):
                                for key in Dict[k].keys():
                                    if name == key:
                                        TrueName.append(Dict[k][key])

                        NewData1.columns = TrueName  # VariabelsName

                        KomPath = os.path.join(newpath, 'kom_' + file_name + file_type)
                        KomDate = linecache.getline(KomPath, 22)

                        Min = KomDate[-3:-1]
                        Hour = KomDate[-6:-4]

                        newname = Hour + Min + "_" + file_name + "_" + file_type + ".csv"

                        NewData1.to_csv(os.path.join("/Users/jinglixin/Desktop/Datapipe/data/CSV",newname))

                        files.close()

                    else:
                        print("No more Files!")

            else:
                continue










