import os
import string

import numpy as np
import pandas as pd
import linecache
import matplotlib.pyplot as plt
from PIL import Image
import tensorflow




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








