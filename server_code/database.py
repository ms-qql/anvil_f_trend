import anvil.secrets
import anvil.email
import anvil.tables as tables
import anvil.tables.query as q
from anvil.tables import app_tables
import anvil.server

import psycopg2
import numpy as np
import pandas as pd
from psycopg2.extensions import register_adapter, AsIs
psycopg2.extensions.register_adapter(np.int64, psycopg2._psycopg.AsIs)
from datetime import datetime, timedelta, timezone

from . import date_time


# This module follows the CRUD (Create, Read, Update, Delete) structure

DATABASE_URL = anvil.secrets.get_secret("BOT_DB_URL")

CREATE_BTC_8h_TABLE = """CREATE TABLE IF NOT EXISTS btc_8h (id SERIAL, time TEXT, open REAL, high REAL, low REAL, close REAL, volume REAL);"""
CREATE_ER_TRADES_TABLE = """CREATE TABLE IF NOT EXISTS er_trades (id SERIAL, time TEXT, close REAL, signal_long REAL, signal_close REAL, signal_short REAL);"""
CREATE_ETH_8h_TABLE = """CREATE TABLE IF NOT EXISTS eth_8h (id SERIAL, time TEXT, open REAL, high REAL, low REAL, close REAL, volume REAL);"""
CREATE_ER_TRADES_ETH_TABLE = """CREATE TABLE IF NOT EXISTS er_trades_eth (id SERIAL, time TEXT, close REAL, signal_long REAL, signal_close REAL, signal_short REAL);"""
# Taken from Tradingview Bitstamp BTCUSDT 8h

SELECT_ALL_ROWS_BTC_8h_TABLE = "SELECT * FROM btc_8h;"
SELECT_DATE_ROWS_BTC_8h_TABLE = "SELECT * FROM btc_8h WHERE (time >= %s) ORDER BY time;"
SELECT_LAST_X_ROWS_BTC_8h_TABLE = "SELECT * FROM btc_8h ORDER BY time DESC LIMIT "

SELECT_ALL_ROWS_ER_TRADES_TABLE = "SELECT * FROM er_trades;"
SELECT_DATE_ROWS_ER_TRADES_TABLE = "SELECT * FROM er_trades WHERE (time >= %s) ORDER BY time;"
SELECT_LAST_X_ROWS_ER_TRADES_TABLE = "SELECT * FROM er_trades ORDER BY time DESC LIMIT "

SELECT_ALL_ROWS_ETH_8h_TABLE = "SELECT * FROM eth_8h;"
SELECT_DATE_ROWS_ETH_8h_TABLE = "SELECT * FROM eth_8h WHERE (time >= %s) ORDER BY time;"
SELECT_LAST_X_ROWS_ETH_8h_TABLE = "SELECT * FROM eth_8h ORDER BY time DESC LIMIT "

SELECT_ALL_ROWS_ER_TRADES_ETH_TABLE = "SELECT * FROM er_trades_eth;"
SELECT_DATE_ROWS_ER_TRADES_ETH_TABLE = "SELECT * FROM er_trades_eth WHERE (time >= %s) ORDER BY time;"
SELECT_LAST_X_ROWS_ER_TRADES_ETH_TABLE = "SELECT * FROM er_trades_eth ORDER BY time DESC LIMIT "

ADD_ROW_BTC_8h_TABLE = """INSERT INTO btc_8h (time, open, high, low, close, volume) VALUES (%s, %s, %s, %s, %s, %s);"""
ADD_ROW_ER_TRADES_TABLE = """INSERT INTO er_trades (time, close, signal_long, signal_close, signal_short) VALUES (%s, %s, %s, %s, %s);"""
ADD_ROW_ETH_8h_TABLE = """INSERT INTO eth_8h (time, open, high, low, close, volume) VALUES (%s, %s, %s, %s, %s, %s);"""
ADD_ROW_ER_TRADES_ETH_TABLE = """INSERT INTO er_trades_eth (time, close, signal_long, signal_close, signal_short) VALUES (%s, %s, %s, %s, %s);"""

dict_keys_8h = ['index','time', 'open', 'high', 'low', 'close', 'volume']
dict_keys_er_trades = ['index','time', 'close', 'signal_long', 'signal_close', 'signal_short']
                                                                        
connection = psycopg2.connect(DATABASE_URL)

# ----------------------------- Create & Load tables ----------------------------------------------------
@anvil.server.callable
def db_test():
    print('DB Test')


@anvil.server.callable
def create_tables():
    print('Table created')
    with connection:
        with connection.cursor() as cursor:
            cursor.execute(CREATE_BTC_8h_TABLE)
            cursor.execute(CREATE_ETH_8h_TABLE)          
            cursor.execute(CREATE_ER_TRADES_TABLE)          
            cursor.execute(CREATE_ER_TRADES_ETH_TABLE)             

# ----------------------------- Read tables -------------------------------------------------------------


@anvil.server.callable
def read_table_cloud(table_name): # combined query for all tables
  # possible selections: oi, funding, ls, liqs, vol, lending, price_spot, price_perp 
    #print('Selection: ', table_name)
    with connection:
        with connection.cursor() as cursor:   
          if table_name.lower() == 'btc_8h':            
            db_command = SELECT_ALL_ROWS_BTC_8h_TABLE
            dict_keys_selection = dict_keys_8h      
          elif table_name.lower() == 'eth_8h':            
            db_command = SELECT_ALL_ROWS_ETH_8h_TABLE
            dict_keys_selection = dict_keys_8h   # same format btc as eth             
          elif table_name.lower() == 'er_trades':            
            db_command = SELECT_ALL_ROWS_ER_TRADES_TABLE
            dict_keys_selection = dict_keys_er_trades     
          elif table_name.lower() == 'er_trades_eth':            
            db_command = SELECT_ALL_ROWS_ER_TRADES_ETH_TABLE
            dict_keys_selection = dict_keys_er_trades               
          else:
            return []
          #print(db_command)
          cursor.execute(db_command)
          tuples = cursor.fetchall()
          list_dicts = []
          for i in range(len(tuples)):
            list_dicts.append(dict(zip(dict_keys_selection, tuples[i])))
          #print(list_dicts)
          return list_dicts  

  
@anvil.server.callable
def read_table_from_date_cloud(table_name, start_date): # combined query for all tables
  # possible selections: oi, funding, ls, liqs, vol, lending, price_spot, price_perp 
    with connection:
        with connection.cursor() as cursor:    
          if table_name.lower() == 'btc_8h':            
            db_command = SELECT_DATE_ROWS_BTC_8h_TABLE
            dict_keys_selection = dict_keys_8h        
          elif table_name.lower() == 'eth_8h':            
            db_command = SELECT_DATE_ROWS_ETH_8h_TABLE
            dict_keys_selection = dict_keys_8h   # same format btc as eth                 
          elif table_name.lower() == 'er_trades':            
            db_command = SELECT_DATE_ROWS_ER_TRADES_TABLE
            dict_keys_selection = dict_keys_er_trades       
          elif table_name.lower() == 'er_trades_eth':            
            db_command = SELECT_DATE_ROWS_ER_TRADES_ETH_TABLE
            dict_keys_selection = dict_keys_er_trades              
          else:
            return []
          #print(db_command)
          cursor.execute(db_command, (start_date,))
          tuples = cursor.fetchall()
          list_dicts = []
          for i in range(len(tuples)):
            list_dicts.append(dict(zip(dict_keys_selection, tuples[i])))
          #print(list_dicts)
          return list_dicts  
                   

# ----------------------- read ohlc price data in specified timeframe
@anvil.server.callable
def resample_df(df, ts='15Min'): 
  try:
    df['close'] = df['index_price']
  except:
    pass
  df['open'] = df['close'].shift(1)    
  df['open'] = df['open'].fillna(df['close'])    
  df['high'] = df[['open', 'close']].max(axis=1)
  df['low'] =  df[['open', 'close']].min(axis=1)
  try:
    df.drop(['index_price'], axis=1, inplace = True) 
  except:
    pass
  try:
    df['time'] = pd.to_datetime(df['time'], format='mixed')
  except:
    print('Error in date converting')   
  df = df.set_index('time')   
  #df_ohlc = df.copy()
  #if ts != '8H':
  #  #columns_dict = {'open': 'first', 'high': 'max', 'low': 'min', 'close': 'last', 'volume': 'sum', 'vwap': 'mean'} #, 'volume': 'sum', 'spot': 'mean'}
  #  columns_dict = {'open': 'first', 'high': 'max', 'low': 'min', 'close': 'last', 'rr_1': 'last', 'gex': 'last', 'gex_delta': 'last', 'oi_funding': 'last'}
  #  df_resample = df_ohlc.resample(ts).agg(columns_dict)
  #else:
  df_resample = df.copy()

  #print('Resample: ', df_resample.tail(), df_resample.info())
  return df_resample

@anvil.server.callable
def read_df_table(name='btc_8h', start_date = '2017-01-01', ts='8H'): 
  """ timesample ts = '5Min', '15Min', '1H', '4H', '1D' etc."""
  if name.lower() == 'btc_8h':            
    db = read_table_from_date_cloud('btc_8h',start_date)     
  elif name.lower() == 'eth_8h':            
    db = read_table_from_date_cloud('btc_8h',start_date)       
  elif name.lower() == 'er_trades':  
    db = read_table_from_date_cloud('er_trades',start_date)      
  elif name.lower() == 'er_trades_eth':  
    db = read_table_from_date_cloud('er_trades_eth',start_date)       
  df = pd.DataFrame(db)
  df_resample = resample_df(df, ts=ts)
  print('Resample: ', df_resample.tail(), df_resample.info())
  return df_resample

@anvil.server.callable
def read_table_last_X_cloud(table_name, number): # combined query for all tables
  # possible selections: oi, funding, ls, liqs, vol, lending, price_spot, price_perp 
    print('Table: ', table_name)
    with connection:
        with connection.cursor() as cursor:
          if table_name.lower() == 'btc_8h':            
            db_command = SELECT_LAST_X_ROWS_BTC_8h_TABLE + str(number) + ";"
            dict_keys_selection = dict_keys_8h      
          elif table_name.lower() == 'eth_8h':            
            db_command = SELECT_LAST_X_ROWS_ETH_8h_TABLE + str(number) + ";"
            dict_keys_selection = dict_keys_8h   # same format btc as eth              
          elif table_name.lower() == 'er_trades':            
            db_command = SELECT_LAST_X_ROWS_ER_TRADES_TABLE + str(number) + ";"
            dict_keys_selection = dict_keys_er_trades      
          elif table_name.lower() == 'er_trades_eth':            
            db_command = SELECT_LAST_X_ROWS_ER_TRADES_ETH_TABLE + str(number) + ";"
            dict_keys_selection = dict_keys_er_trades              
          else:
            return []
          #print(db_command)
          cursor.execute(db_command)
          tuples = cursor.fetchall()
          list_dicts = []
          for i in range(len(tuples)):
            list_dicts.append(dict(zip(dict_keys_selection, tuples[i])))
          print(list_dicts)
          return list_dicts            


def read_df_er_price_table(table_name, start_date):
  if table_name == 'btc_8h':
    df = read_df_table(name='btc_8h', start_date = start_date, ts='8H')
    #print('DF BTC_8h: ', df)
    df_trades = read_df_table(name='er_trades', start_date = start_date, ts='8H')  
  if table_name == 'eth_8h':
    df = read_df_table(name='eth_8h', start_date = start_date, ts='8H')
    #print('DF ETH_8h: ', df)
    df_trades = read_df_table(name='er_trades_eth', start_date = start_date, ts='8H')      
  df = pd.merge(df, df_trades[['signal_long','signal_close']] ,on='time', how='outer') # merge with original matrix dataframes to get only overlap with okx data  , how='outer
  df.replace(0, np.nan, inplace=True)
  #print('DF Merged: ', df)
  return df

# ----------------------------- Update tables -------------------------------------------------------------


# add row to table
@anvil.server.callable
def add_row_table_8h(table_name, time, open, high, low, close, volume):
    with connection:
        with connection.cursor() as cursor:
            #print('Add row: ',table_name, time)
            if table_name.lower() == 'btc_8h':
              db_command = ADD_ROW_BTC_8h_TABLE              
            elif table_name.lower() == 'eth_8h':
              db_command = ADD_ROW_ETH_8h_TABLE                 
            else:
              return []            
            #print(db_command)
            cursor.execute(db_command, (time, open, high, low, close, volume))
    return

# add row to table
@anvil.server.callable
def add_row_table_er_trades(table_name, time, close, signal_long, signal_close, signal_short):
    with connection:
        with connection.cursor() as cursor:
            #print('Add row: ',table_name, time) 
            if table_name.lower() == 'er_trades':
              db_command = ADD_ROW_ER_TRADES_TABLE       
            if table_name.lower() == 'er_trades_eth':
              db_command = ADD_ROW_ER_TRADES_ETH_TABLE                 
            else:
              return []            
            #print(db_command)
            cursor.execute(db_command, (time, close, signal_long, signal_close, signal_short))
    return
  
@anvil.server.callable
def add_df_matrix_8h(df, table_name):
    for d in df.to_dict(orient="records"):
      add_row_table_8h(table_name, d['time'], d['open'], d['high'], d['low'], d['close'], d['volume'])
    return

@anvil.server.callable
def store_table(file, table_name):
  with anvil.media.TempFile(file) as file_name:
    last_row = read_table_last_X_cloud(table_name,1)
    #print('table name: ', table_name)
    print('last row', last_row[0])
    last_date = last_row[0]['time'] # check last date in database
    df = pd.read_csv(file_name, sep=',')
    df = df.replace({np.nan: None})   
    print('File: ', df.tail(2))
    df['time'] = df.apply(lambda row : date_time.convert_date_time_str_datetime(row['time_in'], rounding=False), axis = 1) # convert date_time format into standard world format
    print('time: ', df['time'])
    #delete_table(table_name)
    if table_name.lower() == 'btc_8h':
      for d in df.to_dict(orient="records"):
        if d['time'] > last_date: # Only update if newer than last date in database    
          add_row_table_8h(table_name, d['time'], d['open'], d['high'], d['low'], d['close'], d['volume'])
          print('row added: ', d['time'])
    elif table_name.lower() == 'eth_8h':
      for d in df.to_dict(orient="records"):
        if d['time'] > last_date: # Only update if newer than last date in database    
          add_row_table_8h(table_name, d['time'], d['open'], d['high'], d['low'], d['close'], d['volume'])
          print('row added: ', d['time'])          
    elif table_name.lower() == 'er_trades':
      for d in df.to_dict(orient="records"):
        if d['time'] > last_date: # Only update if newer than last date in database    
          add_row_table_er_trades(table_name, d['time'], d['close'], d['signal_long'], d['signal_close'], d['signal_short'])
          print('row added: ', d['time'])         
    elif table_name.lower() == 'er_trades_eth':
      for d in df.to_dict(orient="records"):
        if d['time'] > last_date: # Only update if newer than last date in database    
          add_row_table_er_trades(table_name, d['time'], d['close'], d['signal_long'], d['signal_close'], d['signal_short'])
          print('row added: ', d['time'])            
    return 

@anvil.server.callable
def store_er_trades_table(file, table_name):
  with anvil.media.TempFile(file) as file_name:
    last_row = read_table_last_X_cloud(table_name,1)
    #print('table name: ', table_name)
    print('last row', last_row[0])
    last_date = last_row[0]['time'] # check last date in database
    df = pd.read_csv(file_name, sep=',')
    df = df.replace({np.nan: None})   
    print('File: ', df.tail(2))
    df['time'] = df.apply(lambda row : date_time.convert_date_time_str_datetime(row['time_in'], rounding=False), axis = 1) # convert date_time format into standard world format
    print('time: ', df['time'])
    #delete_table(table_name)
    for d in df.to_dict(orient="records"):
      if d['time'] > last_date: # Only update if newer than last date in database      
        add_row_table_er_trades(table_name, d['time'], d['close'], d['signal_long'], d['signal_close'], d['signal_short'])
        print('row added: ', d['time'])
    return 
  
@anvil.server.callable
def auto_store_matrix_neo_table(df, table_name):
  last_row = read_table_last_X_cloud(table_name,1)
  last_date = str(last_row[0]['time']) # check last date in database
  #print('Last date: ', last_date)
  #print(df.head(), df.info())
  #df['time'] = pd.to_datetime(df['date_str'], format='%Y-%m-%d %H:%M')
  filt_time = df['time'] > last_date
  df_new = df.loc[filt_time]
  #df_new.rename(columns = {'date_str':'time'}, inplace = True)  
  print('DF new: ', df_new)
  add_df_matrix_8h()(df_new, 'btc_8h')
  return  