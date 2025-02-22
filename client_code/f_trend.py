from ._anvil_designer import f_trendTemplate
from anvil import *
import plotly.graph_objects as go
import anvil.tables as tables
import anvil.tables.query as q
from anvil.tables import app_tables
import anvil.server
import anvil.media
import plotly.graph_objects as go
from datetime import datetime, date, timedelta, timezone
import time
import json

# Drop-down lists based on datatable entries
day_list = ['1','2','3','4','5','6','7','8','9','10','11','12','13','14','15','16','17','18','19','20','21','22','23','24','25','26','27','28','29','30','31']
month_list = ['1','2','3','4','5','6','7','8','9','10','11','12'] 
year_list_start = ['2015','2016','2017','2018','2019','2020','2021','2022','2023','2024','2025']
# user_list = [(user['user']) for user in app_tables.user_invests.search()]
asset_list = ['BTC','ETH','SOL','BNB']

class f_trend(f_trendTemplate):
  def __init__(self, **properties):
    # Set Form properties and Data Bindings.
    self.init_components(**properties)
    #anvil.server.call('create_tables') # Only needed, if there are new tables   
    self.asset_drop_down.items = asset_list     
    self.start_day_drop_down.items = day_list    
    self.start_month_drop_down.items = month_list
    self.start_year_drop_down.items = year_list_start       

  
  # -------------- Own support functions ----------------------------------  
  def convert_to_date(self, month, year):
    return datetime(int(year), int(month), 1)
  
  def convert_to_date_world(self, day, month, year):
    if int(day) < 10:
      day_str = '0' + day
    else:
      day_str = day
    if int(month) < 10:
      month_str = '0' + month
    else:
      month_str = month
    date_world = year + '-' + month_str + '-' + day_str
    print('Chosen date: ', date_world)
    return date_world
    
  def get_start_date(self):
    # Initial values for drop-down menu
    year_selected = '2019' 
    month_selected = '1' 
    day_selected = '1'     
    # Update values in case new field in drop-down is selected
    if self.start_day_drop_down.selected_value:
      day_selected = self.start_day_drop_down.selected_value
    if self.start_month_drop_down.selected_value:
      month_selected = self.start_month_drop_down.selected_value
    if self.start_year_drop_down.selected_value:
      year_selected = self.start_year_drop_down.selected_value
    return self.convert_to_date_world(day_selected, month_selected, year_selected)
  

  def get_asset(self):
    # Initial values for drop-down menu
    asset_selected = 'ETH'   
    # Update values in case new field in drop-down is selected
    if self.asset_drop_down.selected_value:
      asset_selected = self.asset_drop_down.selected_value
    return asset_selected.lower() 

  # -------------- Own functions ----------------------------------  

  def graphs_button_click(self, **event_args):
    """This method is called when the button is clicked"""
    start_date_selected = self.get_start_date()       
    asset_selected = self.get_asset() 
    table_name = asset_selected + '_4h'    
    fig_json = anvil.server.call('update_price_chart', table_name, start_date_selected)
    self.price_plot.figure = json.loads(fig_json) #get data from DB   

  def data_file_loader_change(self, file, **event_args):
    """This method is called when a new file is loaded into this FileLoader"""
    asset_selected = self.get_asset() 
    table_name = asset_selected + '_4h'     
    print(f'Upload price data to {table_name}')
    anvil.server.call('store_price_table',file, table_name) # BTC   
    #anvil.server.call('store_table',file, table_name, asset_selected) # BTC   

  def convert_tv_trades_change(self, file, **event_args):
    """This method is called when a new file is loaded into this FileLoader"""
    asset_selected = self.get_asset() 
    #table_name =  'f_trend_trades_4h_' + asset_selected      
    #print(f'Convert trades for {table_name}')    
    anvil.server.call('store_table',file, 'f_trend_4h_trades', asset_selected) # F_Trend 
    
