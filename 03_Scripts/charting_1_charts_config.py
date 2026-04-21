'''
File: charting_1_charts_config.py
Project: 03_Scripts
File Created: 2024-01-14 14:35:19
Author: Alexej Isaak

Last Modified: 2026-04-21 12:56:22
Modified By: Alexej Isaak

Copyright 2024 - 2025 Alexej Isaak
'''



#%% 0. Packages
# General
import sys
import logging
import sqlite3 as sql
import pandas as pd
from datetime import date
# Custom

#%% 1. General
DATABASE                      = sql.connect("D:/01_Projects/01_Trading_&_Investing/01_Python/Database/assets.db")
PATH_EXPORT_CHARTS            = "D:/01_Projects/01_Trading_&_Investing/01_Python/Charting/04_Analysis/charting_1_charts"
DB_TIMESERIES_TABLE           = "database_3_timeseries_view"
DB_BASE_FIELDS_LIST           = ['date', 'asset_id', 'ticker_database', 'asset_name', 'asset_class_id', 'asset_superclass']
PERFORMANCE_FIELDS_TYPES_DICT = {'PX_LAST'                          : 'pp',
                                 'CHG_PCT_1D'                       : 'rp',
                                 'TOT_RETURN_INDEX_GROSS_DVDS'      : 'pg',
                                 'DAY_TO_DAY_TOT_RETURN_GROSS_DVDS' : 'rg',
                                 'TOT_RETURN_INDEX_NET_DVDS'        : 'pn',
                                 'DAY_TO_DAY_TOT_RETURN_NET_DVDS'   : 'rn'}
FIELD_TYPES_DICT              = {'PX_LAST'                          : 'value',
                                 'PX_OPEN'                          : 'value',
                                 'PX_HIGH'                          : 'value',
                                 'PX_LOW'                           : 'value',
                                 'CHG_PCT_1D'                       : 'return',
                                 'TOT_RETURN_INDEX_GROSS_DVDS'      : 'value',
                                 'DAY_TO_DAY_TOT_RETURN_GROSS_DVDS' : 'return',
                                 'TOT_RETURN_INDEX_NET_DVDS'        : 'value',
                                 'DAY_TO_DAY_TOT_RETURN_NET_DVDS'   : 'return',
                                 'PX_VOLUME'                        : 'value',
                                 'AVERAGE_BID_ASK_SPREAD'           : 'value',
                                 'EARN_YLD'                         : 'rate',
                                 'PE_RATIO'                         : 'value',
                                 'YIELD_TO_WORST'                   : 'rate',
                                 'MODIFIED_DURATION'                : 'value'}
FIELD_COLORS_DICT             = {'PX_LAST'                          : '#1f77b4',
                                 'PX_OPEN'                          : '#FFE066',
                                 'PX_HIGH'                          : '#00CC00',
                                 'PX_LOW'                           : '#FF0000',
                                 'CHG_PCT_1D'                       : '#7FBEE9',
                                 'TOT_RETURN_INDEX_GROSS_DVDS'      : '#42988A',
                                 'DAY_TO_DAY_TOT_RETURN_GROSS_DVDS' : '#70C1B3',
                                 'TOT_RETURN_INDEX_NET_DVDS'        : '#E71712',
                                 'DAY_TO_DAY_TOT_RETURN_NET_DVDS'   : '#F68D8A',
                                 'PX_VOLUME'                        : '#B9AC8C',
                                 'AVERAGE_BID_ASK_SPREAD'           : '#C0C0C8',
                                 'EARN_YLD'                         : '#ED7D31',
                                 'PE_RATIO'                         : '#ED7D31',
                                 'YIELD_TO_WORST'                   : '#9900CC',
                                 'MODIFIED_DURATION'                : '#1B5C78'}
DATA_CATEGORIES_LIST          = ['Full', 'Available']
#%% 2. SQL imports
ASSETS_DATA_DF        = pd.read_sql(sql = f"""
                                           SELECT assets.id, ticker_database , asset_name, asset_class_id, class, subclass_1, subclass_2, COALESCE(class, '') || COALESCE(' ' || subclass_1, '') || COALESCE(' ' || subclass_2, '') AS asset_superclass
                                           FROM assets JOIN classes ON asset_class_id = classes.id 
                                           WHERE date_roll IS NULL
                                           """,
                                    con = DATABASE,
                                    index_col='id')
ASSETS_TICKERS_LIST   = list(ASSETS_DATA_DF['ticker_database'])
RATE_INSTRUMENTS_LIST = list(ASSETS_DATA_DF[ASSETS_DATA_DF['asset_class_id'].isin([31, 34])]['ticker_database']) # 'Fixed Income | Rate', 'Economic Indicator | Rate'
#%% 3. Logging
# logging.basicConfig(handlers = [logging.FileHandler(f"D:/01_Projects/01_Trading_&_Investing/01_Python/Charting/05_Logs/{date.today().strftime('%Y-%m-%d')}_charting_1_charts.log"),
#                                 logging.StreamHandler(sys.stdout)],
#                     encoding = 'utf-8',
#                     level    = logging.INFO,
#                     format   = '%(asctime)s %(message)s', datefmt='%Y-%m-%d %H:%M:%S')