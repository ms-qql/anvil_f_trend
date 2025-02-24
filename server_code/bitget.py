import anvil.secrets
import anvil.email
import anvil.server

import numpy as np
import pandas as pd

from pybitget import Client
from pybitget.utils import random_string
from pybitget.enums import *
from pybitget import logger

from . import datatable

 
######## Bitget ############################################################################################################



# ----------------------------------- Init ----------------------------------------------------------------------------------------------------

# ------------------------ ADD USERS ------------------------------------
# 1) Add user to users list (function read_user_list)
# 2) add api_key (function read_api_key_list)
# 3) add api_secret (function read_api_secret_list)

class trade_bitget():
  
    ''' Class for trading the Binance Spot market for specific user.
    
    Attributes
    ============
    currently 3 different approaches for derivatives - USDC selected:
    a. USDT Perpetual: USDT, USDT as Collateral (One-way and Hedge mode)
    b. USDC Perpetual: USDC and Options, USDC as Collateral (Cross and isolated margin)
    c. Inverse Perpetual: BTC as collateral

    Fees:
    Maker: 0.01%, Taker: 0.06%
    
    Methods
    =======
    read_api_key_secret(self, user) - reads the api key and secret for specific user
    
    write_table_close_signal(self, user, asset, direction) - writes close order in trading table for specific user and asset
    write_table_open_signal(self, user, asset, direction, trade_multi) - writes open order in trading table for specific user ans asset
      directon: long or short, trade_multi = % of available collateral (acc. investment table) to be invested
    write_order_table(self, user, subaccount, asset, trade_direction, order_size, price_asset, close_order, trailing_stop)
      support function for write open and close table; performs actual wrting of table with add. trading parameters such as trailing stop
      
    auto_execute_orders(user) - execute orders listed in order table

    get_collateral(user) - query collateral of user
    get_asset_pos(user, asset) - query position of specific asset of a user
    get_price_asset(self, asset) - query asset price
        
    '''    
    
    def __init__(self, user):        
        self.results = None
        #self.get_data()
        self.df_api = pd.DataFrame({'user': ['user1_ms', 'user2_jf','user3_qq', 'user4_arf','user5_anf','user6_als','user7_ber'],
                        'api_key': [anvil.secrets.get_secret("BITGET_ER_USER1_API_KEY"),'','','','','',''],
                        'api_secret': [anvil.secrets.get_secret("BITGET_ER_USER1_API_SECRET"),'','','','','',''],
                        'passphrase': [anvil.secrets.get_secret("BITGET_ER_USER1_PASSPHRASE"),'','','','','','']                                   
                                   })
        self.read_api_key_secret_bitget(user)    
        self.invest_cap = 1.0           

    #def __repr__(self):
    #    return "Long_Short_Backtester(symbol = {}, start = {}, end = {})".format(self.symbol, self.start, self.end)

    def read_api_key_secret_bitget(self, user):
        filt_api = self.df_api['user'] == user
        df_api_user = self.df_api.loc[filt_api]
        api_user = {'api_key': df_api_user['api_key'].iat[-1], 'api_secret': df_api_user['api_secret'].iat[-1], 'passphrase': df_api_user['passphrase'].iat[-1]}
        #print('API Data: ', user, api_user) 
        return api_user
  
    def write_table_close_signal_bitget(self, user, asset, direction):
      asset_perp = asset + 'PERP'
      subaccount = 'bitget'
      index_price = float(self.get_price_asset_bitget(asset_perp))
      print('Asset, User, Direction, Price: ', asset_perp, user, direction, index_price)  

      free_collateral = float(self.get_collateral_bitget(user))
      position_size = float(self.get_asset_pos_bitget(user, asset_perp)) 
      print(f"Write table: Free Collateral of {free_collateral:.2f} USD and position of {position_size:.4f} {asset}") 
      
      # Execute trades  
      # In Long position
      if direction == 'short':
        # Close existing position
        if position_size > 0: # Dont close if current position in same direction as trade
          print(f"Write table - Close Long: Short at price of {index_price:.0f}")        
          self.write_order_table_bitget(user=user, subaccount=subaccount, trade_direction ='short', asset=asset_perp, price_asset=index_price, close_order=True)
        else:
          print(f"Current position size of {position_size:.3f} in same direction as trade, no closure")   

      # In Short position
      elif direction == 'long':
        # Close existing position        
        if position_size < 0: # Dont close if current position in same direction as trade    
          print(f"Write table - Close Short: Long at price of {index_price:.0f}")        
          self.write_order_table_bitget(user=user, subaccount=subaccount, trade_direction='long', asset=asset_perp, price_asset=index_price, close_order=True)   
        else:
          print(f"Current position size of {position_size:.3f} in same direction as trade, no closure")                      
      else:
        print('Error, unclear trade direction')

      return


    def write_table_open_signal_bitget(self, user, asset, direction, trade_multi):

      user_invest_table = datatable.read_user_invests_table_user(user) # slice for specific user
      asset_perp = asset + 'PERP'
      subaccount = 'bitget'
      index_price = float(self.get_price_asset_bitget(asset_perp))
      print('Asset, User, Direction, Price, Multi: ', asset_perp, user, direction, index_price, trade_multi)  

      invest_share = float(self.invest_cap) * float(trade_multi) # Multiplier added to enable smaller entries
      free_collateral = float(self.get_collateral_bitget(user))
      position_size = float(self.get_asset_pos_bitget(user, asset_perp)) #float(trade_exec.get_ftx_asset_pos(user, subaccount, asset_perp))  # position actions based on user1_ms
      #print('Variable Types: ', type(free_collateral), type(position_size), type(invest_share))
      print(f"Write table: Free Collateral of {free_collateral:.2f} USD and position of {position_size:.4f} {asset} and invest share of {invest_share:.4f}") 
      
      # Execute trades  
      # In Long position
      if direction == 'short':
        # Open new position
        order_size = invest_share / index_price
        print(f"Write table - Short Trigger: Short {order_size:.4f} {asset} at price of {index_price:.0f}")    
        self.write_order_table_bitget(user=user, subaccount=subaccount, trade_direction='short', order_size=order_size, asset=asset_perp, price_asset=index_price)  

      # In Short position
      elif direction == 'long':       
        # Open new position
        order_size = invest_share / index_price
        print(f"Write table - Long Trigger: Long {order_size:.4f} {asset} at price of {index_price:.0f}")    
        self.write_order_table_bitget(user=user, subaccount=subaccount, trade_direction='long', order_size=order_size, asset=asset_perp, price_asset=index_price)           
          
      else:
        print('Error, unclear trade direction')
      return

  
    @anvil.server.callable
    def write_order_table_bitget(self, user: str='user1_ms', subaccount: str='bybit', asset: str='BTC', trade_direction: str='long', order_size: float=None, price_asset: float=None, close_order: bool=False, trailing_stop: float=None): 
      #asset_perp = asset + 'PERP'
      subname = subaccount
      api_data = self.read_api_key_secret_bitget(user)
      client = Client(api_data['api_key'], api_data['api_secret'], api_data['passphrase'], use_server_time=False)     
      # Read information    
      free_collateral = float(self.get_collateral_bitget(user))
      #print('Free Collateral :', free_collateral)
      current_pos = float(self.get_asset_pos_bitget(user, asset)) #float(trade_exec.get_ftx_asset_pos(user, subaccount, asset_perp))  # position actions based on user1_ms
      print(f"Write table: Free Collateral of {free_collateral:.2f} USD and position of {current_pos:.4f} {asset}") 
      # fulfil min size requirements of Bybpit Perps          
      try:
        asset_sz  = order_size * free_collateral          
        if asset == 'BTCPERP':
          asset_size = max(0.001, asset_sz)
        elif asset == 'ETH':
          asset_size = max(0.01, asset_sz)  
        else:
          asset_size = asset_sz
      except:
        asset_size = 0.0           

      if close_order:
        target_pos = 0.0
        datatable.add_row_tradeexecution(user, asset, price_asset, target_pos, current_pos, trade_direction, trailing_stop, subname) 
      elif ('long' in trade_direction): # long order
        print('long order')     
        target_pos = current_pos + asset_size #order_size * free_collateral
        datatable.add_row_tradeexecution(user, asset, price_asset, target_pos, current_pos, trade_direction, trailing_stop, subname)        
      elif ('short' in trade_direction): # short order
        print('short order')     
        target_pos = current_pos - asset_size #order_size * free_collateral 
        datatable.add_row_tradeexecution(user, asset, price_asset, target_pos, current_pos, trade_direction, trailing_stop, subname)        
      else:
        print('Wrong order!')

      print('Bitget ordertable update finished!')    
      return
  

    @anvil.server.callable
    def auto_execute_orders_bitget(self, user):
      #print('Auto Execute Bitget Orders!', user)
      api_data = self.read_api_key_secret_bitget(user)
      client = Client(api_data['api_key'], api_data['api_secret'], api_data['passphrase'], use_server_time=False)  
      #print(dir(client))
  
      # Perform trades per user
      tradeexecution_table = datatable.read_tradeexecution_table_user(user) # slice for specific user
      for row in tradeexecution_table:
        # Execute Bot Order ---------------------------------------------------------------------------------------
        direction = row['trade_direction']
        subaccount = row['subaccount']
        if row['market_order'] and row['subaccount'] == 'bitget':
          batch_size = str(round(abs(row['target_pos'] - row['current_pos']),5))
          limit_price = 0.0
          trade_direction = 'Buy' if row['trade_direction'] == 'long' else 'Sell'
          print(f"Execute Trade {user}: Market order {row['trade_direction']} {row['asset']} at current position of {row['current_pos']:.4f} and target position of {row['target_pos']:.4f} with Quantity: {batch_size}.")
          order_response = self.execute_trade_bitget(user= user, symbol=row['asset'], orderType='Market', side=trade_direction, orderQty=batch_size)
          #order_response = 'Test - Bitget'
          print('Execute Bitget Order', row['asset'], order_response)      
        else:
          print('Error: Wrong exchance or no market order!')
      
      #anvil.server.call('delete_tradeexecution_table') # delete table after trade execution; needs to be changed with best orders / (trailing stop)
      print('Bitget order execution finished!')
        
      return
  
  
    @anvil.server.callable
    def get_collateral_bitget(self, user):
        api_data = self.read_api_key_secret_bitget(user)
        client = Client(api_data['api_key'], api_data['api_secret'], api_data['passphrase'], use_server_time=False)
        collateral = client.mix_get_accounts(productType='UMCBL')['data'][0]['usdtEquity']      
        return collateral   

    @anvil.server.callable 
    def get_asset_pos_bitget(self, user, asset):
        asset = asset.upper()
        asset = asset.replace('PERP', '') # Remove PERP from symbol
        asset = asset.replace('USDT', '') # Remove USDT from symbol         
        api_data = self.read_api_key_secret_bitget(user)
        client = Client(api_data['api_key'], api_data['api_secret'], api_data['passphrase'], use_server_time=False)
        try:
          pos_data_all = client.mix_get_all_positions(productType='UMCBL')['data']          
          positions = max(len(pos_data_all), 1)
          print('Pos Data: ', pos_data_all, positions)
          pos_size = 0.0          
          for pos_nb in range(positions):
            if asset in pos_data_all[pos_nb]['symbol']: # correct asset
              print(f'Asset {asset} selected')              
              size = float(pos_data_all[pos_nb]['total'])    
              direction = pos_data_all[pos_nb]['holdSide']
              pos_size = size if direction == 'long' else -size          
        except:
          pos_size = 0.0
        return pos_size

      
    @anvil.server.callable
    def get_price_btc_bitget(self):   
        symbol = 'BTCUSDT_UMCBL'
        #symbol = 'SBTCSUSDT_SUMCBL'
        user = 'user1_ms'        
        api_data = self.read_api_key_secret_bitget(user)
        client = Client(api_data['api_key'], api_data['api_secret'], api_data['passphrase'], use_server_time=False)
        price_perp = client.mix_get_symbol_index_price(symbol=symbol)['data']['index']
        return price_perp
   
    @anvil.server.callable
    def get_price_asset_bitget(self, asset):
        asset = asset.upper()
        asset = asset.replace('PERP', '') # Remove PERP from symbol
        asset = asset.replace('USDT', '') # Remove USDT from symbol      
        symbol = asset + 'USDT_UMCBL'       
        #symbol = 'BTCUSDT_UMCBL'
        #symbol = 'SBTCSUSDT_SUMCBL'
        user = 'user1_ms'
        api_data = self.read_api_key_secret_bitget(user)
        client = Client(api_data['api_key'], api_data['api_secret'], api_data['passphrase'], use_server_time=False)
        price_perp = client.mix_get_symbol_index_price(symbol=symbol)['data']['index']
        return price_perp  
  
    @anvil.server.callable  
    def execute_trade_bitget(self, user='user1_ms', symbol='BTCUSDT_UMCBL', orderType='Market', side=None, orderQty='0.0', orderPrice='', stopLoss='', takeProfit=''):
        symbol = symbol.upper()
        symbol = symbol.replace('PERP', '') # Remove PERP from symbol
        symbol = symbol.replace('USDT', '') # Remove USDT from symbol  
        symbol = 'LUNA2' if symbol == 'LUNA' else symbol
        symbol_full = symbol + 'USDT_UMCBL' 
        #symbol = 'BTCUSDT_UMCBL' # For Now BTC only !!!!!!!!!!!!!!!!!!!!!!!!!!!!!!
        #symbol = 'SBTCSUSDT_SUMCBL'
        orderTypeOut = orderType.lower()
        if 'BTC' in symbol_full:
          round_digits = 3
        else:
          round_digits = 0             

        orderQuant = str(round(float(orderQty), round_digits)) # round to 4 digits
        sideOut = 'buy_single' if side.lower() == 'buy' else 'sell_single'
        #sideOut = 'open_long' if side.lower() == 'buy' else 'open_short' #buy_single
        print('User, symbol, Filter, Type, Side, Qty: ', user, symbol_full, orderTypeOut, sideOut, orderQuant)
        api_data = self.read_api_key_secret_bitget(user)
        client = Client(api_data['api_key'], api_data['api_secret'], api_data['passphrase'], use_server_time=False)
        try:
          #order_response = 'Test'          
          order_response = client.mix_place_order(symbol=symbol_full, marginCoin="USDT", size=orderQuant, side=sideOut, orderType=orderTypeOut) #, orderPrice=orderPrice, stopLoss=stopLoss, takeProfit=takeProfit)         
        except:
          order_response = 'Order cannot be executed'
        return order_response       
 
    def get_stats_bitget(self, user):
        api_data = self.read_api_key_secret_bitget(user)
        client = Client(api_data['api_key'], api_data['api_secret'], api_data['passphrase'], use_server_time=False)
        # Get Positions and Trade info
        try:
          pos_data_all = client.mix_get_all_positions(productType='UMCBL')['data']  
          positions = max(len(pos_data_all), 1)
          print('Pos Data: ', pos_data_all, positions)
        except:
          print('Pos Data could not be loaded')
        stats = [] # create empty list to store stats data
        stats_new = {}
        for pos_nb in range(positions):
          #print('Pos nb: ', pos_nb)
          try:
            collateral = float(client.mix_get_accounts(productType='UMCBL')['data'][pos_nb]['usdtEquity'])   
          except:
            collateral = 0.0
            print('No collateral')
          # Extract poition data
          try:
            symbol = pos_data_all[pos_nb]['symbol']
            size = float(pos_data_all[pos_nb]['total'])    
            direction = pos_data_all[pos_nb]['holdSide']
            pos_size = size if direction == 'long' else -size
            realised_profits = float(pos_data_all[pos_nb]['achievedProfits']) 
            unrealised_profits = float(pos_data_all[pos_nb]['unrealizedPL'])      
            avg_open_price = float(pos_data_all[pos_nb]['averageOpenPrice'])  
            price_perp = float(client.mix_get_symbol_index_price(symbol=symbol)['data']['index']) 
          except:
            symbol = 'BTCUSDT_UMCBL'
            size = 0.0 #float(pos_data_all[pos_nb]['total'])    
            direction = 'long' #pos_data_all[pos_nb]['holdSide']
            pos_size = size if direction == 'long' else -size
            realised_profits = 0.0 #float(pos_data_all[pos_nb]['achievedProfits']) 
            unrealised_profits = 0.0 #float(pos_data_all[pos_nb]['unrealizedPL'])      
            avg_open_price = 0.0 #float(pos_data_all[pos_nb]['averageOpenPrice']) 
            price_perp = float(client.mix_get_symbol_index_price(symbol=symbol)['data']['index'])             
          stats_new = {
            'symbol': symbol[0:3],          
            'collateral': collateral,
            'pos_size': pos_size,
            'realised_profits': realised_profits,
            'unrealised_profits': unrealised_profits,
            'price': price_perp,
            'avg_open_price': avg_open_price}
          #print('Stats: ', stats)
          #print('Stats new: ', stats_new)          
          stats.append(stats_new) 
          #print('Stats test: ', stats)
        #except:
        #  pass
    
        return stats
