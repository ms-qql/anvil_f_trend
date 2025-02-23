import anvil.secrets
import anvil.tables as tables
import anvil.tables.query as q
from anvil.tables import app_tables
import anvil.server
import anvil.media
import anvil.email

import numpy as np
import pandas as pd
from datetime import datetime, timezone, timedelta
import json

from . import database 
from . import datatable
from . import bitget

######## Main  ############################################################################################################

webhook_passphrase = anvil.secrets.get_secret('FTREND_WEBHOOK_PASSPHRASE')
user_list = [(user['user']) for user in app_tables.user_invests.search()]

# ----------------------------- Own support functions -------------------------------------------------------------

@anvil.server.callable
def send_a_message(subj,txt):
  #anvil.email.send(to=["manfred@aikq.com"],subject=subj,text=txt)
  print('send email:', txt)

def get_user_exchange_list(user):
  user_table = anvil.server.call('read_user_invests_table_user',user)
  for row in user_table:
    exchange_list = []
    if row['bitget']:
      exchange_list.append('bitget') 
    if row['bitmex']: 
      exchange_list.append('bitmex') 
    if row['okx']:
      exchange_list.append('okx')         
  #print(f'User: {user} - Exchanges: {exchange_list}')  
  return exchange_list

def get_start_date(timewindow=100):
  time_now = datetime.now(timezone.utc)
  time_rounded = time_now.replace(minute=0, second=0, microsecond=0) # round to previous full hour
  start_time = time_rounded - timedelta(days=timewindow)
  start_date = start_time.strftime("%Y-%m-%d %H:%M") 
  return start_date

def trigger_close_trade(exchange_list, asset, user, direction):
  #print(f'Close for {user}')
  create_close_trade_signal(exchange_list, asset, user, direction)
  datatable.update_user_trade_status_table_asset(user, 0, asset)       
  auto_execute_orders(exchange_list, user) 
  #datatable.delete_tradeexecution_table()
  return

def trigger_open_trade(exchange_list, asset, user, direction):
  if direction == 'short':
    invest_ratio = datatable.read_invest_ratio_short(user) # Read user specific invest ratios for shorts  
  else:
    invest_ratio = datatable.read_invest_ratio_long(user) # Read user specific invest ratios for longs  
  print(f'Open {direction} for {user} with invest ratio {invest_ratio}')    
  create_open_trade_signal(exchange_list, asset, user, direction, invest_ratio)    
  auto_execute_orders(exchange_list, user) 
  #datatable.delete_tradeexecution_table() 
  if direction == 'short':
    datatable.update_user_trade_status_table_asset(user, -1, asset)  # Store as short trade  
  else:
    datatable.update_user_trade_status_table_asset(user, 1, asset)  # Store as long trade  
  return

def trigger_take_profit(exchange_list, asset, user, direction):
  take_profit_ratio = datatable.read_take_profit_ratio(user) #0.5 # % of investment take as profit
  if direction == 'short':
    invest_ratio = datatable.read_invest_ratio_long(user) * take_profit_ratio # Read user specific invest ratios for shorts  
  else:
    invest_ratio = datatable.read_invest_ratio_short(user) * take_profit_ratio # Read user specific invest ratios for longs  
  print(f'Open {direction} for {user} with invest ratio {invest_ratio}')    
  create_open_trade_signal(exchange_list, asset, user, direction, invest_ratio)    
  auto_execute_orders(exchange_list, user) 
  #datatable.delete_tradeexecution_table() 
  if direction == 'short':
    datatable.update_user_trade_status_table_asset(user, -1, asset)  # Store as short trade  
  else:
    datatable.update_user_trade_status_table_asset(user, 1, asset)  # Store as long trade  
  return


@anvil.server.http_endpoint('/webhook',methods=['POST'])
def internet_stream(**response):
# used for scheduled autoload for all users and strategies
  user = 'user1_ms'  
  start_date = get_start_date() 
  
  action_msg_start_deal = 'start_deal'
  action_msg_take_profit = 'take_profit'
  action_msg_close_order_market = 'close_order'
  
  bb = anvil.server.request.body.get_bytes()
  data = json.loads(bb)
  print('Body: ', data)
  if data['passphrase'] != webhook_passphrase:
        return {
            "code": "error",
            "message": "Nice try, invalid passphrase"
        }
  print('Call Webhook', data)

  order_response = ''
  direction = data['direction'].lower()
  action = data['action'].lower()
  asset = data['ticker'].lower() # Get coin from TV ticker
  asset = asset.lower()
  asset = asset.replace('usdt', '') # Remove USDT from TV ticker
  asset = asset.replace('usd', '') # Remove USD from TV ticker
  asset = asset.replace('ust', '') # Remove UST from TV ticker  
  print(f" Perform {action} with direction {direction} on {asset} ")

  long_trigger = True if action == action_msg_start_deal and direction == 'long' else False
  short_trigger = True if action == action_msg_start_deal and direction == 'short' else False  
  take_profit_long_trigger = True if action == action_msg_take_profit and direction == 'short' else False  
  take_profit_short_trigger = True if action == action_msg_take_profit and direction == 'long' else False    
  close_long_trigger = True if action == action_msg_close_order_market and direction == 'short' else False  
  close_short_trigger = True if action == action_msg_close_order_market and direction == 'long' else False   
  print(f'Long trigger: {long_trigger}, short trigger: {short_trigger}, close trigger: {close_long_trigger}')

  # Check and update risk management table
  trade_status = datatable.read_current_trade_status_asset('user1_ms', asset) # Use user 1 for generic sl, TSL adaptation
  print(trade_status)
  
  if (long_trigger or short_trigger or close_long_trigger or close_short_trigger or take_profit_long_trigger or take_profit_short_trigger):    
    print(f'New trade with trade status: {trade_status}')
    for user in user_list:
      exchange_list = get_user_exchange_list(user)
      print(f'User: {user} - Exchanges: {exchange_list}')
      
      if long_trigger:
        print ('Execute Long Trade with Long Trigger = ', long_trigger)
        trade_status = datatable.read_current_trade_status_asset(user, asset) # Check whether already in trade
        #invest_ratio_long = datatable.read_invest_ratio_long(user) # Read user specific invest ratios for longs
        # Open new Longs
        send_a_message('F-Trend new Long','F-Trend Bot executed new Long!')          
        trigger_open_trade(exchange_list, asset, user, 'long')
      
      elif short_trigger:
        print ('Execute Short Trade with Short Trigger = ', short_trigger)
        trade_status = datatable.read_current_trade_status_asset(user, asset) # Check whether already in trade
        # Open new Shorts
        send_a_message('F-Trend new Short','F-Trend Bot executed new Short!')          
        #trigger_open_trade(exchange_list, asset, user, 'short')        
        
      elif take_profit_long_trigger:
        print ('Take Profit with Short Trigger = ', take_profit_long_trigger)
        trade_status = datatable.read_current_trade_status_asset(user, asset) # Check whether already in trade
        # Open new Shorts
        send_a_message('F-Trend Take Profit','F-Trend Bot has taken profit!')          
        trigger_take_profit(exchange_list, asset, user, 'short')
        
      elif take_profit_short_trigger:
        print ('Take Profit with Long Trigger = ', take_profit_short_trigger)
        trade_status = datatable.read_current_trade_status_asset(user, asset) # Check whether already in trade
        # Open new Shorts
        send_a_message('F-Trend Take Profit','F-Trend Bot has taken profit!')          
        #trigger_take_profit(exchange_list, asset, user, 'long')
      
      elif close_long_trigger: 
        print ('Close Long Trade with Close Trigger = ', close_long_trigger)       
        trade_status = datatable.read_current_trade_status_asset(user, asset) # Check whether already in trade   
        #invest_ratio_short = datatable.read_invest_ratio_short(user) # Read user specific invest ratios for longs    
        if trade_status > 0:        
          send_a_message('F-Trend Close','F-Trend Bot closed existing Longs!')              
          trigger_close_trade(exchange_list, asset, user, 'short')          
        else:
          print('Close order in wrong direction - no action')          
        
      elif close_short_trigger: 
        print ('Close Short Trade with Close Trigger = ', close_short_trigger)       
        trade_status = datatable.read_current_trade_status_asset(user, asset) # Check whether already in trade   
        #invest_ratio_short = datatable.read_invest_ratio_short(user) # Read user specific invest ratios for longs  
        if trade_status < 0:
          send_a_message('F-Trend Close','F-Trend Bot closed existing Shorts!')              
          #trigger_close_trade(exchange_list, asset, user, 'long')  
        else:
          print('Close order in wrong direction - no action')
  return json.dumps({"status": "success"}) 
  
  
# ----------------------------- Execute Trade -------------------------------------------------------------

@anvil.server.callable
def  create_close_trade_signal(exchanges, asset, user, direction):
  # Create signal per exchange
  for exchange in exchanges:
    # Create trade signal per user       
    if exchange.lower() == 'okx':
      print(f'Close {direction} for {user} at Exchange: {exchange}')
      #client = okx.trade_okx(user)
      #client.write_table_close_signal(user, asset, direction)                   
    elif exchange.lower() == 'bitmex':
      print(f'Close {direction} for {user} at Exchange: {exchange}')
      #client = bitmex.trade_bitmex(user)
      #client.write_table_close_signal(user, asset, direction)               
    elif exchange.lower() == 'bitget':
      print(f'Close {direction} for {user} at Exchange: {exchange}')
      client = bitget.trade_bitget(user)
      client.write_table_close_signal_bitget(user, asset, direction)                      
    else:
      print('Wrong Exchange selected')
  return

@anvil.server.callable
def  create_open_trade_signal(exchanges, asset, user, direction, trade_multi):
  # Create signal per exchange
  for exchange in exchanges:  
  # Create trade signal per user         
    if exchange.lower() == 'okx':
      print(f'Open {direction} for {user} at Exchange: {exchange}')      
      #client = okx.trade_okx(user)
      #client.write_table_open_signal(user, asset, direction, trade_multi)    
    elif exchange.lower() == 'bitmex':
      print(f'Open {direction} for {user} at Exchange: {exchange}')  
      #client = bitmex.trade_bitmex(user)
      #client.write_table_open_signal(user, asset, direction, trade_multi)            
    elif exchange.lower() == 'bitget':
      print(f'Open {direction} for {user} at Exchange: {exchange}')  
      client = bitget.trade_bitget(user)
      client.write_table_open_signal_bitget(user, asset, direction, trade_multi)                            
    else:
      print('Wrong Exchange selected')
  return


@anvil.server.callable
def  auto_execute_orders(exchanges, user):
    # Create signal per exchange
  for exchange in exchanges:  
    # Create trade signal per user 
    if exchange.lower() == 'okx':
        client = trade_okx(user)      
        client.auto_execute_orders(user)      
    elif exchange.lower() == 'bitmex':
        client = bitmex.trade_bitmex(user)      
        client.auto_execute_orders_bitmex(user)      
    elif exchange.lower() == 'bitget':
        client = bitget.trade_bitget(user)      
        client.auto_execute_orders_bitget(user)               
  else:
    print('Wrong Exchange selected: ')
  return