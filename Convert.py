import os
import numpy as np
import pandas as pd
import time

def IsFile(path0):#Überprüfen, Mappe oder normale Dokument
    
    filelist = os.listdir(path0)
    for files in filelist:
        if os.path.isfile(path0+'/'+files):
            newpath = path0+'/'+files
            return newpath
    
    else:
        IsFile(path0+'/'+files)#Rekursion



def Convert(path):#Funktion von Umwandlung

     newpath = IsFile(path)
    
    filelist = os.listdir(newpath)#alle normale Dokument finden
   

    for files in filelist:

        file_name = os.path.splitext(files)[0]#Name und Type trennen
        file_type = os.path.splitext(files)[1]

        if file_type ==( ".txt" or ".FPV"):
            dir_path = os.path.join(newpath, files)

            filetest = open(dir_path)
            DataList = []
            for line in filetest:
                for value in line.split():
                    DataList.append(value)#Alle Werte in List Speichern

            NewArray = np.array(DataList)#Im Array umwandeln
            NewArray1 = NewArray.reshape(-1, 6)
            #Graph Zeichnen
            x = NewArray1[:,0]
            y = NewArray1[:,1]
            plt.plot(x,y,linewidth = 2.0 ,color = 'r')
            plt.xlabel("Airway Flow[l/s]")
            plt.ylabel("Real pressure[cmH20]")

            NewData = pd.DataFrame(NewArray1)
            NewData.columns = ['Airway flow[l/s]', 'Real pressure[cmH2O]', 'CO2-conc.[Volt]',
                               'ext.flow[l/st]', 'rel.Lungvol.[Volt]', 'Triggersignal(Insp./Exsp.)']#VariabelsName
            date = time.strftime("%Y_%m_%d",time.locationtime())
            newname = date+"_"+file_name+"_"+file_type + ".csv"#Name: Date_Rampe1_fpv.csv
            NewData.to_csv(newname, index=False)

            filetest.close()

        elif file_type == (".dta" or ".DTA"):

            dir_path = os.path.join(newpath, files)

            filetest = open(dir_path)
            DataList = []
            for line in filetest:
                for value in line.split():
                    DataList.append(value)

            NewArray = np.array(DataList)
            NewArray1 = NewArray.reshape(-1, 20)

            NewData = pd.DataFrame(NewArray1)
            NewData.columns = ['Time Const.[sec]', 'Resistance[cmH2O s/l]', 'Compliance[ml/cmH2O]', 'Delta P [cmH2O]',
                               'max. Flow [l/s]', 'PaO2[mmHg]', 'PaCO2[mmHg]', 'PIP[cmH2O]', 'PEEP [cmH2O]',
                               ' Ex.Tidalv.[ml]', 'In. Tidalv. [ml]', 'Resp. Rate[b/min]', 'Index', 'etCO2 [%]',
                               'max. Vol. [V]',
                               'min. Vol. [V]', 'PaCO2 venous [mmHg]', 'PaO2 venous [mmHg]', 'I/E-Ratio [%]',
                               'MABP [mmHg]']
            date = time.strftime("%Y_%m_%d",locationtime())
            newname = date+"_"+file_name+"_"+file_type + ".csv"
            NewData.to_csv(newname, index=False)

            filetest.close()

        else:
            print("No more Files!")

       



