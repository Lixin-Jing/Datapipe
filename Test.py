import os
import string

import numpy as np
import pandas as pd
import linecache
import matplotlib.pyplot as plt
from PIL import Image
import tensorflow


"""
path1 = '/Users/jinglixin/Desktop/Datapipe/data/Rotterdam1998/fpv/kom_T0E02.FPV'
file1 = open(path1)
str = linecache.getline(path1,7)
base = os.path.basename(path1)
file_name = os.path.splitext(base)[0]
if file_name[0] == 'k':
    path2 = path1[0:56]
    for files in os.listdir(path2):
        FileName = files[-9:-4]
        if FileName == file_name[-5::] and files[0]!= 'k':
            Newpath = os.path.join(path2,files)

            print(Newpath)
"""
"""
files = '/Users/jinglixin/Desktop/Datapipe/data/variableNamesDescriptions.xlsx'
Data = pd.read_excel(files,sheet_name='VariableNames')
VariableName = []

VariableName.append(Data.iloc[25,0]+" L/min")
VariableName.append(Data.iloc[24,0]+" L/min")
VariableName.append(Data.iloc[9,0]+" mmHg")
VariableName.append(Data.iloc[21,0]+" mL")
VariableName.append(Data.iloc[6,0])
"""
"""
files1 = '/Users/jinglixin/Desktop/Datapipe/data/variableNamesDescriptions.xlsx'
Data = pd.read_excel(files1,sheet_name='VariableNames')
Data2 = linecache.getline('/Users/jinglixin/Desktop/Datapipe/data/Luepschen2005/Rampe1.dat', 50)
NewData = pd.DataFrame(Data)
NameList = []

#for words in Data2.split():
a = np.where(NewData == 'I/E')
b = int(a[0])
NameList.append(NewData.iat[b,0]+" "+NewData.iat[b,2])
print(NameList)
"""
"""
path1 = '/Users/jinglixin/Desktop/Datapipe/data/Rotterdam1998/fpv'
for Dokuments in os.listdir(path1):
    file_name = os.path.splitext(Dokuments)[0]
    file_type = os.path.splitext(Dokuments)[1]
    
    if file_name[0]=='k':
        continue
    else:
        KomPath = os.path.join(path1,'kom_'+file_name+file_type)
        KomDate = linecache.getline(KomPath,7)

        Min = KomDate[-3:-1]
        Hour = KomDate[-6:-4]
        print(Hour+Min)
"""

def AutomatischPlot(path0):#Einlesen die CSV-Daten
    for root,dirs,files in os.walk(path0):
        for name in files:
            newpath = os.path.join(root,name)
            CsvData = pd.read_csv(newpath)
            for Colunms in CsvData.columns:
                x = CsvData[Colunms]#Einlesen der VariabelsName
                plt.xlabel("Samples")
                plt.title(Colunms)
                plt.plot(x, linewidth =2.0, color = 'b')
                plt.show()








