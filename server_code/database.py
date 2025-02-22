import anvil.email
import anvil.tables as tables
import anvil.tables.query as q
from anvil.tables import app_tables
import anvil.server
import anvil.secrets

import psycopg2
import numpy as np
import pandas as pd
from psycopg2.extensions import register_adapter, AsIs
psycopg2.extensions.register_adapter(np.int64, psycopg2._psycopg.AsIs)
from datetime import datetime, timedelta, timezone

from . import date_time


# This module follows the CRUD (Create, Read, Update, Delete) structure

DATABASE_URL = anvil.secrets.get_secret("BOT_DB_URL")

CREATE_4H_TABLE_BTC = """CREATE TABLE IF NOT EXISTS btc_4h (id SERIAL, time TEXT, open REAL, high REAL, low REAL, close REAL, volume REAL);"""
CREATE_4H_TABLE_ETH = """CREATE TABLE IF NOT EXISTS eth_4h (id SERIAL, time TEXT, open REAL, high REAL, low REAL, close REAL, volume REAL);"""
CREATE_4H_TABLE_SOL = """CREATE TABLE IF NOT EXISTS sol_4h (id SERIAL, time TEXT, open REAL, high REAL, low REAL, close REAL, volume REAL);"""
CREATE_4H_TABLE_BNB = """CREATE TABLE IF NOT EXISTS bnb_4h (id SERIAL, time TEXT, open REAL, high REAL, low REAL, close REAL, volume REAL);"""
CREATE_4H_TABLE_GOLD = """CREATE TABLE IF NOT EXISTS gold_4h (id SERIAL, time TEXT, open REAL, high REAL, low REAL, close REAL, volume REAL);"""
CREATE_4H_TABLE_SILVER = """CREATE TABLE IF NOT EXISTS silver_4h (id SERIAL, time TEXT, open REAL, high REAL, low REAL, close REAL, volume REAL);"""
CREATE_4H_TABLE_SPY = """CREATE TABLE IF NOT EXISTS spy_4h (id SERIAL, time TEXT, open REAL, high REAL, low REAL, close REAL, volume REAL);"""
CREATE_4H_TABLE_NASDAQ = """CREATE TABLE IF NOT EXISTS nasdaq_4h (id SERIAL, time TEXT, open REAL, high REAL, low REAL, close REAL, volume REAL);"""
CREATE_4H_TABLE_OIL = """CREATE TABLE IF NOT EXISTS oil_4h (id SERIAL, time TEXT, open REAL, high REAL, low REAL, close REAL, volume REAL);"""

CREATE_FTREND_4H_TRADES_TABLE = """CREATE TABLE IF NOT EXISTS f_trend_4h_trades (id SERIAL, time TEXT, close REAL, signal_long REAL, signal_close REAL, signal_short REAL);"""
CREATE_FTREND_4H_TRADES_TABLE_ETH = """CREATE TABLE IF NOT EXISTS f_trend_4h_trades_eth (id SERIAL, time TEXT, close REAL, signal_long REAL, signal_close REAL, signal_short REAL);"""
CREATE_FTREND_4H_TRADES_TABLE_SOL = """CREATE TABLE IF NOT EXISTS f_trend_4h_trades_sol (id SERIAL, time TEXT, close REAL, signal_long REAL, signal_close REAL, signal_short REAL);"""
CREATE_FTREND_4H_TRADES_TABLE_BNB = """CREATE TABLE IF NOT EXISTS f_trend_4h_trades_bnb (id SERIAL, time TEXT, close REAL, signal_long REAL, signal_close REAL, signal_short REAL);"""
CREATE_FTREND_4H_TRADES_TABLE_GOLD = """CREATE TABLE IF NOT EXISTS f_trend_4h_trades_gold (id SERIAL, time TEXT, close REAL, signal_long REAL, signal_close REAL, signal_short REAL);"""
CREATE_FTREND_4H_TRADES_TABLE_SILVER = """CREATE TABLE IF NOT EXISTS f_trend_4h_trades_silver (id SERIAL, time TEXT, close REAL, signal_long REAL, signal_close REAL, signal_short REAL);"""
CREATE_FTREND_4H_TRADES_TABLE_SPY = """CREATE TABLE IF NOT EXISTS f_trend_4h_trades_spy (id SERIAL, time TEXT, close REAL, signal_long REAL, signal_close REAL, signal_short REAL);"""
CREATE_FTREND_4H_TRADES_TABLE_NASDAQ = """CREATE TABLE IF NOT EXISTS f_trend_4h_trades_nasdaq (id SERIAL, time TEXT, close REAL, signal_long REAL, signal_close REAL, signal_short REAL);"""
CREATE_FTREND_4H_TRADES_TABLE_OIL = """CREATE TABLE IF NOT EXISTS f_trend_4h_trades_oil (id SERIAL, time TEXT, close REAL, signal_long REAL, signal_close REAL, signal_short REAL);"""

# Taken from Tradingview Bitstamp BTCUSDT 4h

BASE_QUERY_SELECT_ALL_ROWS_4H = "SELECT * FROM {};"
BASE_QUERY_SELECT_DATE_ROWS_4H = "SELECT * FROM {} WHERE (time >= %s) ORDER BY time;"
BASE_QUERY_SELECT_LAST_X_ROWS_4H = "SELECT * FROM {} ORDER BY time DESC LIMIT "

SELECT_ALL_ROWS_4H_TRADES = "SELECT * FROM f_trend_4h_trades;"
BASE_QUERY_SELECT_ALL_ROWS_4H_TRADES = "SELECT * FROM f_trend_4h_trades_{};"

SELECT_DATE_ROWS_4H_TRADES = "SELECT * FROM f_trend_4h_trades WHERE (time >= %s) ORDER BY time;"
BASE_QUERY_SELECT_DATE_ROWS_4H_TRADES = "SELECT * FROM f_trend_4h_trades_{} WHERE (time >= %s) ORDER BY time;"

SELECT_LAST_X_ROWS_4H_TRADES = "SELECT * FROM f_trend_4h_trades ORDER BY time DESC LIMIT "
BASE_QUERY_SELECT_LAST_X_ROWS_4H_TRADES = "SELECT * FROM f_trend_4h_trades_{} ORDER BY time DESC LIMIT "


BASE_QUERY_ADD_ROW_4H = """INSERT INTO {} (time, open, high, low, close, volume) VALUES (%s, %s, %s, %s, %s, %s);"""

ADD_ROW_4H_TRADES = """INSERT INTO f_trend_4h_trades (time, close, signal_long, signal_close, signal_short) VALUES (%s, %s, %s, %s, %s);"""
BASE_QUERY_ADD_ROW_4H_TRADES = """INSERT INTO {} (time, close, signal_long, signal_close, signal_short) VALUES (%s, %s, %s, %s, %s);"""


dict_keys_4h = ['index','time', 'open', 'high', 'low', 'close', 'volume']
dict_keys_trades = ['index','time', 'close', 'signal_long', 'signal_close', 'signal_short']
                                                                        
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
            cursor.execute(CREATE_4H_TABLE_BTC)       
            cursor.execute(CREATE_4H_TABLE_ETH)             
            cursor.execute(CREATE_4H_TABLE_SOL)            
            cursor.execute(CREATE_4H_TABLE_BNB)      
            cursor.execute(CREATE_4H_TABLE_GOLD)            

            cursor.execute(CREATE_FTREND_4H_TRADES_TABLE)                          
            cursor.execute(CREATE_FTREND_4H_TRADES_TABLE_ETH)                      
            cursor.execute(CREATE_FTREND_4H_TRADES_TABLE_SOL)   
            cursor.execute(CREATE_FTREND_4H_TRADES_TABLE_BNB)                      
            cursor.execute(CREATE_FTREND_4H_TRADES_TABLE_GOLD)                        
       


# --------------------------------- DB queries -----------------------------------------------
# Query Price DB
def get_db_command_select_price(table_name, type='select_date'):
    # type: 'select_all', 'select date', 'select_x' 

    table_name = table_name.lower()
    type = type.lower()

    if type == 'select_date':
      command = BASE_QUERY_SELECT_DATE_ROWS_4H.format(table_name)
    elif type == 'select_x':
      command = BASE_QUERY_SELECT_LAST_X_ROWS_4H.format(table_name)
    else:
      command = BASE_QUERY_SELECT_ALL_ROWS_4H.format(table_name)
    
    print('Command for DB query: ', command)
    return command  

# Query Trade DB
def get_db_command_select_trade(table_name, type='select_date'):
    # type: 'select_all', 'select date', 'select_x' 

    table_name = table_name.lower()
    type = type.lower()
    
    if table_name == 'f_trend_4h_trades': # special treatment for btc (No asset name)
      if type == 'select_date':
        command = SELECT_DATE_ROWS_4H_TRADES
      elif type == 'select_x':
        command = SELECT_LAST_X_ROWS_4H_TRADES
      else:
        command = SELECT_ALL_ROWS_4H_TRADES
      return command  
      
    else:    
      try: 
        table_name = table_name.replace('f_trend_4h_trades_', '')
      except:
        pass

      if type == 'select_date':
        command = BASE_QUERY_SELECT_DATE_ROWS_4H_TRADES.format(table_name)
      elif type == 'select_x':
        command = BASE_QUERY_SELECT_LAST_X_ROWS_4H_TRADES.format(table_name)
      else:
        command = BASE_QUERY_SELECT_ALL_ROWS_4H_TRADES.format(table_name)
     
      print('Command for DB query: ', command)
      return command  



# Query Price DB
def get_db_command_add_price(table_name):

    table_name = table_name.lower()
    type = type.lower()

    if type == 'select_date':
      command = BASE_QUERY_SELECT_DATE_ROWS_4H.format(table_name)
    elif type == 'select_x':
      command = BASE_QUERY_SELECT_LAST_X_ROWS_4H.format(table_name)
    else:
      command = BASE_QUERY_SELECT_ALL_ROWS_4H.format(table_name)
    
    print('Command for DB query: ', command)
    return command  


# ----------------------------- Read tables -------------------------------------------------------------

'''
@anvil.server.callable
def read_table_cloud(table_name): # combined query for all tables
  # possible selections: oi, funding, ls, liqs, vol, lending, price_spot, price_perp 
    #print('Selection: ', table_name)
    with connection:
        with connection.cursor() as cursor:   
          if 'f_trend' in table_name.lower(): # trading table
            if 'btc' in table_name.lower(): # special treatment for btc
              db_command = SELECT_ALL_ROWS_4H_TRADES    
            else:    
              db_command = get_db_command_select_trade('BTC')
            dict_keys_selection = dict_keys_trades                       


          if table_name.lower() == 'btc_4h':            
            db_command = SELECT_ALL_ROWS_BTC_4H
            dict_keys_selection = dict_keys_4h     
          elif table_name.lower() == 'eth_4h':            
            db_command = SELECT_ALL_ROWS_ETH_4H_TABLE
            dict_keys_selection = dict_keys_4h                         
            """elif table_name.lower() == 'f_trend_4h_trades':            
            db_command = SELECT_ALL_ROWS_4H_TRADES
            dict_keys_selection = dict_keys_trades     
            elif table_name.lower() == 'f_trend_4h_trades_eth':            
            db_command = SELECT_ALL_ROWS_FTREND_4H_TRADES_TABLE_ETH
            dict_keys_selection = dict_keys_trades   """           
          else:
            return []
          #print(db_command)
          cursor.execute(db_command)
          tuples = cursor.fetchall()
          list_dicts = []
          for i in range(len(tuples)):
            list_dicts.append(dict(zip(dict_keys_selection, tuples[i])))
          #print(list_dicts)
          return list_dicts  '''

  
@anvil.server.callable
def read_table_from_date_cloud(table_name, start_date, type='select_date'): # combined query for all tables
    # type: 'select_all', 'select date', 'select_x' 
    print('Read from DB: ', table_name)
    table_name = table_name.lower()
    with connection:
        with connection.cursor() as cursor:    
          if 'f_trend' in table_name.lower(): # trading table
            db_command = get_db_command_select_trade(table_name, type)             
            dict_keys_selection = dict_keys_trades  

          else: 
            db_command = get_db_command_select_price(table_name, type)  
            dict_keys_selection = dict_keys_4h                                   
          
          print(db_command)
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
  df_resample = df.copy()

  #print('Resample: ', df_resample.tail(), df_resample.info())
  return df_resample

@anvil.server.callable
def read_df_table(name='btc_4h', start_date = '2017-01-01', ts='4H'): 
  """ timesample ts = '5Min', '15Min', '1H', '4H', '1D' etc."""
  #print('Read table: ', name)
  db = read_table_from_date_cloud(name.lower(), start_date)         
  df = pd.DataFrame(db)
  #print('Read DF: ', df)
  df_resample = resample_df(df, ts=ts)
  #print('Resample: ', df_resample.tail(), df_resample.info())
  return df_resample

@anvil.server.callable
def read_table_last_X_cloud(table_name, number, type='select_x'): # combined query for all tables
    # type: 'select_all', 'select date', 'select_x' 
    print('Read from DB: ', table_name)
    table_name = table_name.lower()
    with connection:
        with connection.cursor() as cursor:    
          if 'f_trend' in table_name.lower(): # trading table
            db_command = get_db_command_select_trade(table_name, type) + str(number) + ";"            
            dict_keys_selection = dict_keys_trades  

          else: 
            db_command = get_db_command_select_price(table_name, type) + str(number) + ";" 
            dict_keys_selection = dict_keys_4h     

          print(db_command)
          cursor.execute(db_command)
          tuples = cursor.fetchall()
          list_dicts = []
          for i in range(len(tuples)):
            list_dicts.append(dict(zip(dict_keys_selection, tuples[i])))
          #print(list_dicts)
          return list_dicts            

def remove_duplicate_times(df):
  #df = df.reset_index(drop=True) 
  #print('Duplicates: ', df)
  df['time_in'] = pd.to_datetime(df.index)  
  df = df.drop_duplicates(subset=['time_in'], keep='first')  
  df['time_in'] = df['time_in'].dt.strftime('%Y-%m-%d %H:%M')  
  return df

def read_df_ftrend_price_table(table_name, start_date):
  print('Read DF: ', table_name)
  table_name = table_name.lower()
  if 'btc' in table_name.lower(): # trading table
    df = read_df_table(name='btc_4h', start_date = start_date, ts='4H')
    #print('DF BTC_4h: ', df)
    df_trades = read_df_table(name='f_trend_4h_trades', start_date = start_date, ts='4H')  

  else: 
    df = read_df_table(name=table_name, start_date = start_date, ts='4H') # read price data

    asset = table_name.replace('_4h', '')    
    table_name = 'f_trend_4h_trades_' + asset
    df_trades = read_df_table(name=table_name, start_date = start_date, ts='4H') # read trade data   

  
  #print('DF Trades: ', table_name, df_trades)  
  df = pd.merge(df, df_trades[['signal_long','signal_close']] ,on='time', how='outer') # merge with original matrix dataframes to get only overlap with okx data  , how='outer
  df.replace(0, np.nan, inplace=True)
  df = remove_duplicate_times(df)
  #print('DF Merged: ', df)

  filt_long = df['signal_long'] == 1
  df_long = df.loc[filt_long]
  #print('DF Long: ', df_long)
  
  filt_signal = (df['signal_long'] == 1) | (df['signal_close'] == 1)
  df_signal = df.loc[filt_signal]
  print('DF Signals: ', df_signal)
  return df

# ----------------------------- Update tables -------------------------------------------------------------


# add row to table
@anvil.server.callable
def add_row_table_4h(table_name, time, open, high, low, close, volume):
    with connection:
        with connection.cursor() as cursor:
            db_command = BASE_QUERY_ADD_ROW_4H.format(table_name)    
            #print(db_command)
            cursor.execute(db_command, (time, open, high, low, close, volume))
    return

# add row to table
@anvil.server.callable
def add_row_table_trades(table_name, time, close, signal_long, signal_close, signal_short):
    with connection:
        with connection.cursor() as cursor:
            #print('Add row: ',table_name, time) 
            if table_name.lower() == 'f_trend_4h_trades':
              db_command = ADD_ROW_4H_TRADES                                   
            else:
              db_command = BASE_QUERY_ADD_ROW_4H_TRADES.format(table_name)             
            #print(db_command)
            cursor.execute(db_command, (time, close, signal_long, signal_close, signal_short))
    return
  
@anvil.server.callable
def add_df_matrix_4h(df, table_name):
    for d in df.to_dict(orient="records"):
      add_row_table_4h(table_name, d['time'], d['open'], d['high'], d['low'], d['close'], d['volume'])
    return

  
@anvil.server.callable
def convert_trade_table(file, table_name):
  with anvil.media.TempFile(file) as file_name:
    df = pd.read_csv(file_name, sep=',')
    df = df.replace({np.nan: None})
   
    try:
      df = df[['Type','Date/Time','Price USD']]
    except:
      df = df[['Type','Date/Time','Price USDT']]

    df['Date/Time'] = pd.to_datetime(df['Date/Time'])
    df['time'] = df['Date/Time'].dt.strftime('%Y-%m-%d %H:%M')

    # Create signal columns based on Type
    df['signal_long'] = (df['Type'].str.contains('Entry long')).astype(int)
    df['signal_short'] = (df['Type'].str.contains('Entry short')).astype(int) 
    df['signal_close'] = (df['Type'].str.contains('Exit')).astype(int)    

    df = df.drop(['Type', 'Date/Time'], axis=1)
    try:
      df = df.rename(columns={'Price USD': 'close'})
    except:
      df = df.rename(columns={'Price USDT': 'close'}) 

    print(df)
    return df


def prepare_store_table(file, table_name):    
    df = convert_trade_table(file, table_name)
    df = date_time.round_time_to_nearest_hour(df)
    #df = pd.read_csv(file_name, sep=',')
    df = df.replace({np.nan: None})
    try:
      df = df.rename(columns={'Volume': 'volume'})
    except:
      pass
    print('File: ', df.tail(2), df.info())

    # Convert csv format into correct dataframe and adapt to UTC timezone
    df['time_in'] = df['time'].astype(str)
    df['time_in'] = pd.to_datetime(df['time_in'])

    # Convert time_to always 00:00, 08:00 and 16:00 irrespective of summer time
    df['time_in'] = df['time_in'].apply(lambda x: x - pd.Timedelta(hours=1) if x.hour in [1, 9, 17] else x)
    df['time_in'] = df['time_in'].apply(lambda x: x - pd.Timedelta(hours=2) if x.hour in [2, 10, 18] else x)   
    df['time_in'] = df['time_in'].apply(lambda x: x - pd.Timedelta(hours=3) if x.hour in [3, 11, 19] else x)       

    df['time'] = df.apply(lambda row : date_time.convert_date_time_str_datetime(row['time_in'], rounding=False), axis = 1) # convert date_time format into standard world format
    print('Converted File: ', df.tail(2))
    
    return df
   
@anvil.server.callable
def store_table(file, table_name_in, asset):
  # adapt table_name for selected asset
  if asset.lower() == 'btc':
    table_name = table_name_in
  elif 'f_trend' in asset.lower():
    table_name = table_name_in + '_' + asset
  else:
    table_name = table_name_in    
  print('Table name: ', table_name)

  with anvil.media.TempFile(file) as file_name:
    last_row = read_table_last_X_cloud(table_name,1)
    print('table name DB: ', table_name)
    #print('last row', last_row[0])
    last_date = last_row[0]['time'] # check last date in database
    #print('Last date DB: ', last_date)
    df = prepare_store_table(file, table_name) # Perform all required reformattings and adaptations
    #delete_table(table_name)
       
    #if table_name.lower() == 'f_trend_4h_trades':
    if 'f_trend_4h_trades' in table_name.lower():      
      for d in df.to_dict(orient="records"):
        if d['time'] > last_date: # Only update if newer than last date in database    
          add_row_table_trades(table_name, d['time'], d['close'], d['signal_long'], d['signal_close'], d['signal_short'])
          print('row added: ', d['time'])      
    return 


@anvil.server.callable
def store_price_table(file, table_name):

  with anvil.media.TempFile(file) as file_name:
    print('table name: ', table_name)    
    last_row = read_table_last_X_cloud(table_name,1)
    print('last row', last_row[0])
    last_date = last_row[0]['time'] # check last date in database
    #print('Last date DB: ', last_date)
    df = pd.read_csv(file_name, sep=',')
    df = df.replace({np.nan: None})
    try:
      df = df.rename(columns={'Volume': 'volume'})
    except:
      pass

    print('File: ', df.tail(2), df.info())

    # Convert csv format into correct dataframe and adapt to UTC timezone
    df['time_in'] = df['time'].astype(str)
    df['time_in'] = pd.to_datetime(df['time_in'])

    # Convert time_to always 00:00, 08:00 and 16:00 irrespective of summer time
    df['time_in'] = df['time_in'].apply(lambda x: x - pd.Timedelta(hours=1) if x.hour in [1, 5, 9, 13, 17, 21] else x)
    df['time_in'] = df['time_in'].apply(lambda x: x - pd.Timedelta(hours=2) if x.hour in [2, 6, 10, 14, 18, 22] else x)   
    df['time_in'] = df['time_in'].apply(lambda x: x - pd.Timedelta(hours=3) if x.hour in [3, 7, 11, 15, 19, 23] else x)       

    df['time'] = df.apply(lambda row : date_time.convert_date_time_str_datetime(row['time_in'], rounding=False), axis = 1) # convert date_time format into standard world format
    try:
      df.drop(['time_in'], axis=1, inplace = True) 
    except:
      pass    
    print('Converted File: ', df.tail(2))

    for d in df.to_dict(orient="records"):
      if d['time'] > last_date: # Only update if newer than last date in database    
        add_row_table_4h(table_name, d['time'], d['open'], d['high'], d['low'], d['close'], d['volume'])
        print('row added: ', table_name, d['time'])             
    return 

def save_data(df, filename):
    """
    Save data to CSV file
    
    Args:
        df (pd.DataFrame): DataFrame to save
        filename (str): Output filename
    """
    os.makedirs('data', exist_ok=True)
    filepath = os.path.join('data', filename)
    try:
      df.to_csv(filepath)
    except:
       print(f'Saving {filename} failed')
    print(f"Data saved to {filepath}")