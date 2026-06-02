import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import os
import folium
from geopy.distance import geodesic
from  geopy.geocoders import Nominatim
import time
import streamlit as st
from streamlit_folium import st_folium

def load_data(inp_1):
    try:
        H_to_C = pd.read_excel(inp_1)
        return {
            'Out_1': H_to_C,
            'Status': 'Success',
            'Shape': H_to_C.shape,
            'Columns': H_to_C.columns.tolist()
        }
    except FileNotFoundError:
        print(f"Error: File '{inp_1}' not found.")
        return {'Out_1': None, 'Status': 'FileNotFound'}
    except ValueError as ve:
        print(f"ValueError: {ve}")
        return {'Out_1': None, 'Status': 'ValueError'}
    except Exception as e:
        print(f"Unexpected error: {e}")
        return {'Out_1': None, 'Status': 'Error'}

Data_dict = load_data(inp_1='Home_College_Lat_Long.xlsx')
pd.set_option('display.max_columns', None)

data_df = Data_dict['Out_1']
columns_df = Data_dict['Columns']

if data_df is not None:
    print("Data loaded successfully!")
    print(data_df.tail())
    print(columns_df)
else:
    print("Data loading failed. Status:", Data_dict['Status'])

# Data Cleaning..:
def cleaning_Data(inpu_2):
    check_null = inpu_2.isnull().sum()
    return check_null
print(cleaning_Data(inpu_2=data_df))
#
# '''No Null values here '''
#
def safe_distance(row):
    try:
        return geodesic(
            (row["Trainer_Lat"], row["Trainer_Lon"]),
            (row["College_Lat"], row["College_Lon"])
        ).km
    except Exception as e:
        print(f"Error in row {row.name}: {e}")
        return None

data_df["Distance_km"] = data_df.apply(safe_distance, axis=1)
print(data_df[["Trainer_Code", "College_Code", "Distance_km"]].head())
#
# To know the trainer ID Unique
def T_id(inp_3):
    Trainer_id = inp_3['Trainer_Code'].unique()
    return Trainer_id
print(T_id(inp_3=data_df))
#
user_need = input('Enter the Trainer ID to know about Details: ').upper()
trainer_details = data_df[data_df['Trainer_Code']==user_need].copy()
if not trainer_details.empty:
    trainer_home = [trainer_details.iloc[0]['Trainer_Lat'], trainer_details.iloc[0]['Trainer_Lon']]
    trainer_details['Distance_from_home'] = trainer_details.apply(
        lambda row: geodesic(trainer_home, (row['College_Lat'], row['College_Lon'])).km, axis=1)
    near_colleges = trainer_details[trainer_details['Distance_km']<30]
    if not near_colleges.empty:
        m = folium.Map(location=trainer_home, zoom_start=11)
        # print(near_colleges)
        folium.Marker(
            trainer_home,
            popup=f"Trainer: {user_need} (Home)",
            icon=folium.Icon(color="blue", icon="home")
        ).add_to(m)

        for _, row in near_colleges.iterrows():
            folium.Marker(
                [row['College_Lat'], row['College_Lon']],
                popup=f"College: {row['College_Code']} ({row['Distance_from_home']:.2f} km)",
                icon=folium.Icon(color="green", icon="graduation-cap")
            ).add_to(m)
            folium.PolyLine(
                [trainer_home, (row['College_Lat'], row['College_Lon'])],
                color="red",
                weight=2,
                tooltip=f"{row['Distance_from_home']:.2f} km"
            ).add_to(m)
        m.save(f"{user_need}_colleges_within30km.html")
        print(f"Map saved as {user_need}_colleges_within30km.html")
    else:
        print('No colleges')
else:
    print(f"No records found for {user_need}")






# Finding Distance B/W college and Trainer Home Using Geopy lib
# def get_code(pincode):
#     row  = data_df
# Geoloc = Nominatim(user_agent='pincode_distance',timeout=10)
#
# def get_corr(pincode,retries = 3):
#     for attempt in range(retries):
#         try:
#             loc = Geoloc.geocode(str(pincode))
#             if loc:
#                 return (loc.latitude,loc.longitude)
#         except Exception as e:
#             print(f"Attempts:{attempt+1},failes:{e}")
#             time.sleep(2)
#     return None
#
# def dis_from_pin(T_pin,C_pin):
#     trainer_cod = get_corr(T_pin)
#     college_cod = get_corr(C_pin)
#     if trainer_cod and college_cod:
#         return geodesic(trainer_cod,college_cod).km
#     else:
#         return None
# data_df['Distance_using_Pin'] = data_df.apply(lambda row:dis_from_pin(row["Trainer_Pincode"], row["College_Pincode"]),
#     axis=1)
# print(data_df)
# def add_distance(df):
#     df["Distance_Using_Geopy"] = df.apply(
#         lambda row: geodesic(
#             (row["Trainer_Lat"], row["Trainer_log"]),
#             (row["Coll_Lat"], row["Coll_Log"])
#         ).km,
#         axis=1
#     )
#     return df
#
# data_df_1 = add_distance(data_df)
# print(data_df_1)
# # Desccribe Data
# print(data_df.columns)
#
# # Filetr below 30KM
# def filter_km(inp_df, max_km=30):
#     return inp_df[inp_df["Distance_Using_Geopy"] <= max_km]
#
# df_filter = filter_km(data_df)
# pd.set_option('display.max_columns',None)
# print(df_filter)
#
# trainer_lat = df_filter['Trainer_Lat'].iloc[0]
# trainer_lon = df_filter['Trainer_log'].iloc[0]
# trainer_id = df_filter['TrainerID'].iloc[0]
#
# # Create map centered on trainer
# m = folium.Map(location=[trainer_lat, trainer_lon], zoom_start=12)
#
# # Trainer marker
# popup_text = f"TrainerID: {trainer_id}<br>Home: ({trainer_lat:.6f}, {trainer_lon:.6f})"
# folium.CircleMarker(
#     location=[trainer_lat, trainer_lon],
#     radius=8,
#     color="red",
#     fill=True,
#     fill_color="red",
#     popup=popup_text,
#     tooltip="Trainer Home"
# ).add_to(m)
#
#
# for _, row in df_filter.iterrows():
#     folium.Marker(
#         [row["Coll_Lat"], row["Coll_Log"]],
#         popup=f"College {row['College_Code']} ({row['Distance_Using_Geopy']:.2f} km)",
#         icon=folium.Icon(color="blue", icon="graduation-cap", prefix="fa")
#     ).add_to(m)
#
#     folium.PolyLine(
#         [(trainer_lat, trainer_lon), (row["Coll_Lat"], row["Coll_Log"])],
#         color="green",
#         tooltip=f"{row['Distance_Using_Geopy']:.2f} km"
#     ).add_to(m)
#
# # m.save("trainer_home_to_colleges_geopy.html")
# print("Map created! Open trainer_home_to_colleges_geopy.html in your browser.")
