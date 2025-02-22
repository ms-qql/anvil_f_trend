'''
import anvil.secrets
import anvil.email
import anvil.tables as tables
import anvil.tables.query as q
from anvil.tables import apps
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

#CREATE_BTC_4h = """CREATE TABLE IF NOT EXISTS btc_8h (id SERIAL, time TEXT, open REAL, high REAL, low REAL, close REAL, volume REAL);"""
CREATE_ETH_4h = """CREATE TABLE IF NOT EXISTS eth_4h (id SERIAL, time TEXT, open REAL, high REAL, low REAL, close REAL, volume REAL);"""
CREATE_SOL_4h = """CREATE TABLE IF NOT EXISTS sol_4h (id SERIAL, time TEXT, open REAL, high REAL, low REAL, close REAL, volume REAL);"""
CREATE_BNB_4h = """CREATE TABLE IF NOT EXISTS bnb_4h (id SERIAL, time TEXT, open REAL, high REAL, low REAL, close REAL, volume REAL);"""
#CREATE_XRP_4h = """CREATE TABLE IF NOT EXISTS xrp_4h (id SERIAL, time TEXT, open REAL, high REAL, low REAL, close REAL, volume REAL);"""

CREATE_FTREND_TRADES = """CREATE TABLE IF NOT EXISTS ftrend_trades (id SERIAL, time TEXT, asset REAL, close REAL, signal_long REAL, signal_close REAL, signal_short REAL);"""
# Taken from Tradingview Bitstamp BTCUSDT 8h

SELECT_ALL_ROWS_FTREND_TRADES = "SELECT * FROM ftrend_trades;"
SELECT_DATE_ROWS_FTREND_TRADES = "SELECT * FROM ftrend_trades WHERE (time >= %s) ORDER BY time;"
SELECT_LAST_X_ROWS_FTREND_TRADES = "SELECT * FROM ftrend_trades ORDER BY time DESC LIMIT "
SELECT_ALL_ROWS_FTREND_TRADES_ASSET = "SELECT * FROM ftrend_trades WHERE (asset == %s) ORDER BY time;"
SELECT_DATE_ROWS_FTREND_TRADES_ASSET = "SELECT * FROM ftrend_trades WHERE ((asset == %s AND time >= %s) ORDER BY time;"
SELECT_LAST_X_ROWS_FTREND_TRADES_ASSET = "SELECT * FROM ftrend_trades WHERE (asset == %s) ORDER BY time DESC LIMIT "

SELECT_ALL_ROWS_ETH_4h = "SELECT * FROM eth_4h;"
SELECT_DATE_ROWS_ETH_4h = "SELECT * FROM eth_4h WHERE (time >= %s) ORDER BY time;"
SELECT_LAST_X_ROWS_ETH_4h = "SELECT * FROM eth_4h ORDER BY time DESC LIMIT "

SELECT_ALL_ROWS_SOL_4h = "SELECT * FROM sol_4h;"
SELECT_DATE_ROWS_SOL_4h = "SELECT * FROM sol_4h WHERE (time >= %s) ORDER BY time;"
SELECT_LAST_X_ROWS_SOL_4h = "SELECT * FROM sol_4h ORDER BY time DESC LIMIT "

SELECT_ALL_ROWS_BNB_4h = "SELECT * FROM bnb_4h;"
SELECT_DATE_ROWS_BNB_4h = "SELECT * FROM bnb_4h WHERE (time >= %s) ORDER BY time;"
SELECT_LAST_X_ROWS_BNB_4h = "SELECT * FROM bnb_4h ORDER BY time DESC LIMIT "

ADD_ROW_ETH_4h = """INSERT INTO eth_8h (time, open, high, low, close, volume) VALUES (%s, %s, %s, %s, %s, %s);"""
ADD_ROW_SOL_4h = """INSERT INTO sol_8h (time, open, high, low, close, volume) VALUES (%s, %s, %s, %s, %s, %s);"""
ADD_ROW_BNB_4h = """INSERT INTO bnb_8h (time, open, high, low, close, volume) VALUES (%s, %s, %s, %s, %s, %s);"""

ADD_ROW_FTREND_TRADES = """INSERT INTO ftrend_trades (time, asset, close, signal_long, signal_close, signal_short) VALUES (%s, %s, %s, %s, %s, %s);"""

dict_keys_4h = ['index','time', 'open', 'high', 'low', 'close', 'volume']
dict_keys_ftrend_trades = ['index','time', 'asset', 'close', 'signal_long', 'signal_close', 'signal_short']
                                                                        
connection = psycopg2.connect(DATABASE_URL)

# ----------------------------- Create & Load tables ----------------------------------------------------
@anvil.server.callable
def db_test():
    print('DB Test')


@anvil.server.callable
def creates():
    print('Table created')
    with connection:
        with connection.cursor() as cursor:
            cursor.execute(CREATE_ETH_4h)          
            cursor.execute(CREATE_SOL_4h)  
            cursor.execute(CREATE_BNB_4h)            
            cursor.execute(CREATE_FTREND_TRADES)                      

# ----------------------------- Read tables -------------------------------------------------------------


@anvil.server.callable
def read_all(table_name): # combined query for all tables
  # possible selections: oi, funding, ls, liqs, vol, lending, price_spot, price_perp 
    #print('Selection: ', table_name)
    with connection:
        with connection.cursor() as cursor:   
          if table_name.lower() == 'eth_4h':              
            db_command = SELECT_ALL_ROWS_ETH_4h         
          elif table_name.lower() == 'sol_4h':              
            db_command = SELECT_ALL_ROWS_SOL_4h     
          elif table_name.lower() == 'bnb_4h':              
            db_command = SELECT_ALL_ROWS_BNB_4h               
          elif table_name.lower() == 'ftrend_trades':            
            db_command = SELECT_ALL_ROWS_FTREND_TRADES
            dict_keys_selection = dict_keys_ftrend_trades                  
          else:
            print('Wrong Table!')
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
def read_trades_asset_all(table_name, asset): # combined query for all tables
  # possible selections: oi, funding, ls, liqs, vol, lending, price_spot, price_perp 
    with connection:
        with connection.cursor() as cursor:                 
          if table_name.lower() == 'ftrend_trades':            
            db_command = SELECT_ALL_ROWS_FTREND_TRADES
            dict_keys_selection = dict_keys_ftrend_trades                  
          else:
            print('Wrong Table!')
            return []

          cursor.execute(db_command, (asset, ))
          tuples = cursor.fetchall()
          list_dicts = []
          for i in range(len(tuples)):
            list_dicts.append(dict(zip(dict_keys_selection, tuples[i])))
          #print(list_dicts)
          return list_dicts 
  
@anvil.server.callable
def read_from_date(table_name, start_date): # combined query for all tables
  # possible selections: oi, funding, ls, liqs, vol, lending, price_spot, price_perp 
    with connection:
        with connection.cursor() as cursor:    
          if table_name.lower() == 'eth_4h':              
            db_command = SELECT_DATE_ROWS_ETH_4h         
          elif table_name.lower() == 'sol_4h':              
            db_command = SELECT_DATE_ROWS_SOL_4h     
          elif table_name.lower() == 'bnb_4h':              
            db_command = SELECT_DATE_ROWS_BNB_4h               
          elif table_name.lower() == 'ftrend_trades':            
            db_command = SELECT_DATE_ROWS_FTREND_TRADES
            dict_keys_selection = dict_keys_ftrend_trades                  
          else:
            print('Wrong Table!')
            return []

          cursor.execute(db_command, (start_date,))
          tuples = cursor.fetchall()
          list_dicts = []
          for i in range(len(tuples)):
            list_dicts.append(dict(zip(dict_keys_selection, tuples[i])))
          #print(list_dicts)
          return list_dicts  
                   
  
@anvil.server.callable
def read_trades_asset_from_date(table_name, start_date, asset): # combined query for all tables
  # possible selections: oi, funding, ls, liqs, vol, lending, price_spot, price_perp 
    with connection:
        with connection.cursor() as cursor:                 
          if table_name.lower() == 'ftrend_trades':            
            db_command = SELECT_DATE_ROWS_FTREND_TRADES
            dict_keys_selection = dict_keys_ftrend_trades                  
          else:
            print('Wrong Table!')
            return []

          cursor.execute(db_command, (start_date, asset))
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
  df_resample = df.copy()
  #print('Resample: ', df_resample.tail(), df_resample.info())
  return df_resample

@anvil.server.callable
def read_df(name='eth_4h', start_date = '2017-01-01', ts='4H'): 
  """ timesample ts = '5Min', '15Min', '1H', '4H', '1D' etc."""
  if name.lower() == 'eth_4h':            
    db = read_from_date('eth_4h',start_date)     
  elif name.lower() == 'sol_4h':            
    db = read_from_date('sol_4h',start_date)       
  elif name.lower() == 'bnb_4h':            
    db = read_from_date('bnb_4h',start_date)      
  elif name.lower() == 'ftrend_trades':  
    db = read_from_date('ftrend_trades',start_date)          
  df = pd.DataFrame(db)
  df_resample = resample_df(df, ts=ts)
  print('Resample: ', df_resample.tail(), df_resample.info())
  return df_resample

@anvil.server.callable
def read_last_X(table_name, number): # combined query for all tables
  # possible selections: oi, funding, ls, liqs, vol, lending, price_spot, price_perp 
    print('Table: ', table_name)
    with connection:
        with connection.cursor() as cursor:   
          elif table_name.lower() == 'eth_4h':            
            db_command = SELECT_LAST_X_ROWS_ETH_4h + str(number) + ";"
            dict_keys_selection = dict_keys_4h   # same format btc as eth      
          elif table_name.lower() == 'bnb_4h':            
            db_command = SELECT_LAST_X_ROWS_BNB_4h + str(number) + ";"
            dict_keys_selection = dict_keys_4h   # same format btc as eth    
          elif table_name.lower() == 'sol_4h':            
            db_command = SELECT_LAST_X_ROWS_SOL_4h + str(number) + ";"
            dict_keys_selection = dict_keys_4h   # same format btc as eth              
          elif table_name.lower() == 'er_trades':            
            db_command = SELECT_LAST_X_ROWS_FTREND_TRADES + str(number) + ";"
            dict_keys_selection = dict_keys_ftrend_trades                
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

"""
def read_df_ftrend_price(table_name, start_date):
  if table_name == 'eth_8h':
    df = read_df(name='eth_8h', start_date = start_date, ts='8H')
    #print('DF ETH_8h: ', df)
    df_trades = read_df(name='er_trades_eth', start_date = start_date, ts='8H')      
  df = pd.merge(df, df_trades[['signal_long','signal_close']] ,on='time', how='outer') # merge with original matrix dataframes to get only overlap with okx data  , how='outer
  df.replace(0, np.nan, inplace=True)
  #print('DF Merged: ', df)
  return df """

# ----------------------------- Update tables -------------------------------------------------------------


# add row to table
@anvil.server.callable
def add_row_4h(table_name, time, open, high, low, close, volume):
    with connection:
        with connection.cursor() as cursor:
            #print('Add row: ',table_name, time)           
            if table_name.lower() == 'eth_4h':
              db_command = ADD_ROW_ETH_4h      
            elif table_name.lower() == 'sol_4h':
              db_command = ADD_ROW_SOL_4h   
            elif table_name.lower() == 'bnb_4h':
              db_command = ADD_ROW_BNB_4h             
            else:
              return []            
            #print(db_command)
            cursor.execute(db_command, (time, open, high, low, close, volume))
    return

# add row to table
@anvil.server.callable
def add_row_ftrend_trades(table_name, time, asset, close, signal_long, signal_close, signal_short):
    with connection:
        with connection.cursor() as cursor:
            #print('Add row: ',table_name, time) 
            if table_name.lower() == 'ftrend_trades':
              db_command = add_row_ftrend_trades                     
            else:
              return []            
            #print(db_command)
            cursor.execute(db_command, (time, asset, close, signal_long, signal_close, signal_short))
    return
  
@anvil.server.callable
def add_df_ftrend_4h(df, table_name):
    for d in df.to_dict(orient="records"):
      add_row_4h(table_name, d['time'], d['open'], d['high'], d['low'], d['close'], d['volume'])
    return

@anvil.server.callable
def store(file, table_name):
  with anvil.media.TempFile(file) as file_name:
    last_row = read_last_X(table_name,1)
    #print('table name: ', table_name)
    print('last row', last_row[0])
    last_date = last_row[0]['time'] # check last date in database
    df = pd.read_csv(file_name, sep=',')
    df = df.replace({np.nan: None})   
    print('File: ', df.tail(2))
    df['time'] = df.apply(lambda row : date_time.convert_date_time_str_datetime(row['time_in'], rounding=False), axis = 1) # convert date_time format into standard world format
    print('time: ', df['time'])
    #delete(table_name)
    if '4h' in table_name.lower():
      for d in df.to_dict(orient="records"):
        if d['time'] > last_date: # Only update if newer than last date in database    
          add_row_4h(table_name, d['time'], d['open'], d['high'], d['low'], d['close'], d['volume'])
          print('row added: ', d['time'])
       
    elif table_name.lower() == 'ftrend_trades':
      for d in df.to_dict(orient="records"):
        if d['time'] > last_date: # Only update if newer than last date in database    
          add_row_ftrend_trades(table_name, d['time'], d['asset'], d['close'], d['signal_long'], d['signal_close'], d['signal_short'])
          print('row added: ', d['time'])         
          
    return 

"""
@anvil.server.callable
def store_er_trades(file, table_name):
  with anvil.media.TempFile(file) as file_name:
    last_row = read_last_X(table_name,1)
    #print('table name: ', table_name)
    print('last row', last_row[0])
    last_date = last_row[0]['time'] # check last date in database
    df = pd.read_csv(file_name, sep=',')
    df = df.replace({np.nan: None})   
    print('File: ', df.tail(2))
    df['time'] = df.apply(lambda row : date_time.convert_date_time_str_datetime(row['time_in'], rounding=False), axis = 1) # convert date_time format into standard world format
    print('time: ', df['time'])
    #delete(table_name)
    for d in df.to_dict(orient="records"):
      if d['time'] > last_date: # Only update if newer than last date in database      
        add_row_ftrend_trades(table_name, d['time'], d['close'], d['signal_long'], d['signal_close'], d['signal_short'])
        print('row added: ', d['time'])
    return 
  
@anvil.server.callable
def auto_store_matrix_neo(df, table_name):
  last_row = read_last_X(table_name,1)
  last_date = str(last_row[0]['time']) # check last date in database
  #print('Last date: ', last_date)
  #print(df.head(), df.info())
  #df['time'] = pd.to_datetime(df['date_str'], format='%Y-%m-%d %H:%M')
  filt_time = df['time'] > last_date
  df_new = df.loc[filt_time]
  #df_new.rename(columns = {'date_str':'time'}, inplace = True)  
  print('DF new: ', df_new)
  add_df_ftrend_4h()(df_new, 'btc_8h')
  return  """ 

  '''