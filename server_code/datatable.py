import anvil.secrets
import numpy as np
import pandas as pd

import anvil.email
import anvil.tables as tables
import anvil.tables.query as q
from anvil.tables import app_tables
import anvil.server

# This module follows the CRUD (Create, Read, Update, Delete) structure

# ----------------------------- Create & Load tables ----------------------------------------------------


# ----------------------------- Read tables -------------------------------------------------------------

@anvil.server.callable
def read_tradeexecution_table():
  return app_tables.trade_execution.search()

@anvil.server.callable
def read_tradeexecution_table_user(user):
  return app_tables.trade_execution.search(user=user)

@anvil.server.callable
def read_user_invests_table_user(user):
  return app_tables.user_invests.search(user=user)

@anvil.server.callable
def read_trade_status_table():
  return app_tables.trade_status.search()

@anvil.server.callable
def read_stats_table(user):
  return app_tables.stats.search(user=user)  
  
@anvil.server.callable
def read_current_trade_status(user):
  status = app_tables.trade_status.search(user=user)[0]
  #status = app_tables.trade_status.search(tables.order_by("in_trade"))[0]
  #print('Current trade status: ', status['in_trade'])
  return status['in_trade']  
  
@anvil.server.callable
def read_current_trade_status_asset(user, asset):
  status = app_tables.trade_status.search(user=user)[0]
  in_trade_asset = 'in_trade_' + asset.lower()
  return status[in_trade_asset] 
  
def read_invest_ratio_long(user):
  status = app_tables.user_invests.search(user=user)[0]
  return float(status['invest_long'])
  
def read_invest_ratio_short(user):
  status = app_tables.user_invests.search(user=user)[0]
  return float(status['invest_short']) 
  
def read_take_profit_ratio(user):
  status = app_tables.user_invests.search(user=user)[0]
  return float(status['take_profit_ratio'])

def read_sl(asset):
  status = app_tables.risk_mgmt.search(asset=asset)[0]
  return status['sl'] 
  
def read_trailing_sl(asset):
  status = app_tables.risk_mgmt.search(asset=asset)[0]
  return status['trailing_sl'] 
# ----------------------------- Update tables -------------------------------------------------------------
@anvil.server.callable
def update_user_trade_status_table(user, in_trade):
  current_trade_status = read_current_trade_status(user)
  print(f'Original Trade status: {current_trade_status} for {user}')
  delete_user_trade_status_table(user)
  app_tables.trade_status.add_row(user=user, in_trade=in_trade)
  print(f'Trade status updated to {in_trade} for {user}')
  return 

@anvil.server.callable
def add_row_trade_status_table(user, in_trade):
  app_tables.trade_status.add_row(user=user, in_trade=in_trade)
  return  

@anvil.server.callable
def add_row_trade_status_table_asset(user, in_trade, asset):
  app_tables.trade_status.add_row(user=user, in_trade_btc=in_trade)
  return

@anvil.server.callable
def update_user_trade_status_table_asset(user, in_trade, asset):
  in_trade_asset = 'in_trade_' + asset.lower()
  current_trade_status = read_current_trade_status_asset(user, asset)
  print(f'Original Trade status: {current_trade_status} for {user}')
  user_row = app_tables.trade_status.get(user=user) # Read whole row for selected user
  user_row[in_trade_asset] = in_trade # update trade status for provided asset
  #delete_user_trade_status_table(user)
  #add_row_trade_status_table_asset(user, in_trade, asset)
  print(f'Trade status {asset} updated to {in_trade} for {user}')
  return 
  
@anvil.server.callable
def update_risk_mgmt_table(asset, sl, trailing_sl):
  delete_risk_mgmt_table(asset)
  initial_row_risk_mgmt(asset, sl, trailing_sl)
  return 

@anvil.server.callable
def add_row_tradeexecution(user, asset, price_asset, target_pos, current_pos, trade_direction, trail_stop, subaccount):
  app_tables.trade_execution.add_row(user=user, asset=asset, price=price_asset,target_pos=target_pos,current_pos=current_pos,trade_direction=trade_direction,market_order=True, trail_stop=trail_stop, subaccount=subaccount)
  return  

@anvil.server.callable
def add_row_tradeexecution_open(user, asset, price_asset, target_pos, current_pos, trade_direction, trail_stop):
  app_tables.trade_execution_open.add_row(user=user, asset=asset, price=price_asset,target_pos=target_pos,current_pos=current_pos,trade_direction=trade_direction,market_order=True, trail_stop=trail_stop)
  return  


def initial_row_risk_mgmt(asset, sl, trailing_sl):
  if len(app_tables.risk_mgmt.search()) == 0:
    app_tables.risk_mgmt.add_row(asset=asset, sl=sl,trailing_sl=trailing_sl)
  return

@anvil.server.callable
def  add_row_stats_table(user, asset, position, invest_ratio, collateral, unrealised_profits, realised_profits, avg_open_price, price):
  app_tables.stats.add_row(user=user, asset=asset, position=position, invest_ratio=invest_ratio, collateral=collateral, unrealised_profits=unrealised_profits, realised_profits=realised_profits, avg_open_price=avg_open_price, price=price)
  print('Stats: row added!')
  return  
  
# ----------------------------- Delete tables -------------------------------------------------------------

# delete all existing entries in table
@anvil.server.callable
def delete_tradeexecution_table():
  rows = app_tables.trade_execution.search()
  for row in rows:
    row.delete()
  print('Trade execution table deleted!')
  return

@anvil.server.callable
def delete_trade_status_table():
  rows = app_tables.trade_status.search()
  for row in rows:
    row.delete()
  print('Trade status table deleted!')
  return

@anvil.server.callable
def delete_stats_table():
  rows = app_tables.stats.search()
  for row in rows:
    row.delete()
  return
  
@anvil.server.callable
def delete_user_trade_status_table(user):
  rows = app_tables.trade_status.search(user=user)
  for row in rows:
    row.delete()
  print('Trade status table deleted for: ', user)
  return

@anvil.server.callable
def delete_risk_mgmt_table(asset):
  rows = app_tables.risk_mgmt.search()
  for row in rows:
    row.delete()
  #print('Trade status table deleted!')
  return