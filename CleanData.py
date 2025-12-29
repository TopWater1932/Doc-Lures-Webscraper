import pandas as pd
import numpy as np
import openpyxl
import math

df = pd.read_excel('./archive/ALL_PODCAST_CONTENT_FINAL.xlsx')

dfClean = pd.DataFrame()

for i, elems in df.iterrows():

    smryText = ""

    for e in elems[1:]:

        if pd.isna(e):
            continue
        elif e.startswith("Related"):
            continue
        else:
            smryText += e

    newDfRow = pd.DataFrame({"Text": [smryText]})
    dfClean = pd.concat([dfClean,newDfRow],ignore_index=True)
    print(dfClean)

dfClean.to_excel('./archive/ALL_PODCAST_CONTENT_FINAL_CLEAN.xlsx')