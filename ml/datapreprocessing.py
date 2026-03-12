import pandas as pd
import numpy as np

df = pd.read_csv("city_day.csv", encoding="latin1")
print(df.columns)

df['Date'] = pd.to_datetime(df['Date'])
df = df.drop("AQI_Bucket", axis=1)


def missing_values_table(df):
        mis_val = df.isnull().sum()
        mis_val_percent = 100 * df.isnull().sum() / len(df)
        mis_val_table = pd.concat([mis_val, mis_val_percent], axis=1)
        mis_val_table_ren_columns = mis_val_table.rename(
        columns = {0 : 'Missing Values', 1 : '% of Total Values'})
        mis_val_table_ren_columns = mis_val_table_ren_columns[
            mis_val_table_ren_columns.iloc[:,1] != 0].sort_values(
        '% of Total Values', ascending=False).round(1)
        print ("Your selected dataframe has " + str(df.shape[1]) + " columns.\n"      
            "There are " + str(mis_val_table_ren_columns.shape[0]) +
              " columns that have missing values.")
        return mis_val_table_ren_columns

missing_values= missing_values_table(df)
print(missing_values)

'''
Your selected dataframe has 16 columns.
There are 14 columns that have missing values.
            Missing Values  % of Total Values
Xylene               18109               61.3
PM10                 11140               37.7
NH3                  10328               35.0
Toluene               8041               27.2
Benzene               5623               19.0
AQI                   4681               15.9
AQI_Bucket            4681               15.9
PM2.5                 4598               15.6
NOx                   4185               14.2
O3                    4022               13.6
SO2                   3854               13.1
NO2                   3585               12.1
NO                    3582               12.1
CO                    2059                7.0
'''

# As we can see, Xylene's concentration is missing for over 60% of the entries, hence we have to drop it to maintain accuracy of our model.
df = df.drop('Xylene', axis=1)
print(df.columns)

# Also we have to drop every row that doesnt have AQI value since it is our target
df = df.dropna(subset=["AQI"])

#PM10, NH3, Toluene, Benzene is missing for a significant amount of the entries but we cannot drop them since they are one of the major constituents of AQI, so we perform city-wise median imputation
cols = ["PM10", "NH3", "Toluene", "Benzene"]

for col in cols:
    city_median = df.groupby("City")[col].transform("median")
    df[col] = df[col].fillna(city_median)
    df[col] = df[col].fillna(df[col].median())


# we can perform global median imputation for rest of the columns
df["PM2.5"] = df["PM2.5"].fillna(df["PM2.5"].median())
df["NO"] = df["NO"].fillna(df["NO"].median())
df["NO2"] = df["NO2"].fillna(df["NO2"].median())
df["NOx"] = df["NOx"].fillna(df["NOx"].median())
df["CO"] = df["CO"].fillna(df["CO"].median())
df["SO2"] = df["SO2"].fillna(df["SO2"].median())
df["O3"] = df["O3"].fillna(df["O3"].median())

missing_values= missing_values_table(df)
print(missing_values)
#"There are 0 columns that have missing values." good. now our data is clean

print(df.shape)
#"(24850, 14)" and we still have 24850 rows to work with

#Extracting useful info from date, as ml model can only work with numerical values and cant handle date format
df["month"] = df["Date"].dt.month
df["day"] = df["Date"].dt.day
df["day_of_week"] = df["Date"].dt.dayofweek   # 0 = Monday
df.drop(columns=["Date"], inplace=True)

#one hot encoding the cities
df = pd.get_dummies(df, columns=["City"], drop_first=True, dtype=int)

df.to_csv('processed_data.csv', index=False)