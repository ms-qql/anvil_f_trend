#import anvil.files
#from anvil.files import data_files
import anvil.email
import anvil.users
import anvil.tables as tables
import anvil.tables.query as q
from anvil.tables import app_tables

import anvil.server
import anvil.media
import json

import numpy as np
import pandas as pd
import math
import datetime
import dateutil.parser
from datetime import datetime, date, timedelta
import time
import plotly.graph_objects as go

from . import date_time
#from . import datatable
from . import database




######## graphs ############################################################################################################

# chart titles
charttitle_price = 'Price (USD)' 

# ------ Show Graphs ---------------------------------------------------------------------------------------

def hlc3(df):
  hlc3 = (df['high'] + df['low'] + df['close'])/3
  return hlc3

@anvil.server.callable
def update_price_chart(table_name, start_date):  
  #print('Price Chart!')
  #start_date = '2017-01-01' # matrix_bot.get_start_date() #'2023-01-01'
  df = database.read_df_ftrend_price_table(table_name, start_date)
  
  #x_axis = df['time']
  x_axis = df.index
  y_axis_price = df['close']
  y_axis_signal_long = df['signal_long'] * df['close']
  y_axis_signal_close = df['signal_close'] * df['close']  

  fig = go.Figure(go.Scatter(
          x = x_axis, 
          y = y_axis_price,
          mode = 'lines',
          name = 'Price'))

  fig.add_trace(go.Scatter(
          x = x_axis, 
          y = y_axis_signal_close,
          mode = 'markers',
          marker=dict(size=8, color='red',symbol='cross'),    
          name = 'Peaks'))
  fig.add_trace(go.Scatter(
          x = x_axis, 
          y = y_axis_signal_long,
          mode = 'markers',
          marker=dict(size=8, color='green',symbol='cross'),    
          name = 'Bottoms'))
            
  fig.update_layout(
      title = charttitle_price,
      legend={'orientation':'h'},
      paper_bgcolor= 'white', #Aussenrand,
      plot_bgcolor= 'white') #'#363636') # specify layout
  fig.update_yaxes(showgrid=True, gridwidth=1, gridcolor='silver',zeroline=True, zerolinewidth=2, zerolinecolor='silver')

  return fig.to_json() 


