#%% 0. Packages
# General
import os
import re
import pandas as pd
# Custom
import charting_2_datacheck_config as cfg
import database_3_timeseries_class as ts # From PYTHONPATH -> "D:/01_Projects/01_Trading_&_Investing/01_Python/Database/03_Scripts"

#%% 1. Start
if __name__ == '__main__':
    # Script parameters
    UPDATE_SQL  = True
    SAVE_CHARTS = True
    OPEN_CHARTS = False
    print("")
    for ticker_bloomberg in cfg.ASSETS_TICKERS_LIST:
        # Prepare data
        asset_id         = cfg.ASSETS_DATA_DF[cfg.ASSETS_DATA_DF['ticker_bloomberg'] == ticker_bloomberg].index[0]
        asset_name       = re.sub(r'[<>:"/\\|?*]', '-', cfg.ASSETS_DATA_DF[cfg.ASSETS_DATA_DF['ticker_bloomberg'] == ticker_bloomberg]['asset_name'].iloc[0])
        asset_class      = cfg.ASSETS_DATA_DF[cfg.ASSETS_DATA_DF['ticker_bloomberg'] == ticker_bloomberg]['asset_class'].iloc[0]
        asset_subclass_1 = cfg.ASSETS_DATA_DF[cfg.ASSETS_DATA_DF['ticker_bloomberg'] == ticker_bloomberg]['asset_subclass_1'].iloc[0]
        asset_subclass_2 = cfg.ASSETS_DATA_DF[cfg.ASSETS_DATA_DF['ticker_bloomberg'] == ticker_bloomberg]['asset_subclass_2'].iloc[0]
        asset_superclass = cfg.ASSETS_DATA_DF[cfg.ASSETS_DATA_DF['ticker_bloomberg'] == ticker_bloomberg]['asset_superclass'].iloc[0]
        cfg.logging.info(f"[{asset_id}] {ticker_bloomberg} \t: UPDATE_SQL={UPDATE_SQL}, SAVE_CHARTS={SAVE_CHARTS}, OPEN_CHARTS={OPEN_CHARTS}")
        # Find minimum and maximum dates
        dates_min_list = []
        dates_max_list = []
        for field in cfg.PERFORMANCE_FIELDS_TYPES_DICT.keys():
            data_date_df = pd.read_sql(sql       = f"SELECT date, {field} FROM {cfg.DB_TIMESERIES_TABLE} WHERE ticker_bloomberg = '{ticker_bloomberg}'",
                                       con       = cfg.DATABASE,
                                       index_col = 'date')
            data_date_df.index = pd.to_datetime(data_date_df.index)
            data_date_df.dropna(inplace=True)
            dates_min_list.append(data_date_df.index.min() - pd.tseries.offsets.BDay(1) if cfg.FIELD_TYPES_DICT[field] == 'return' else data_date_df.index.min())
            dates_max_list.append(data_date_df.index.max())
        available_data_date_min = max(dates_min_list)
        available_data_date_max = min(dates_max_list)
        # Performance series Full
        performance_series_full_pp   = ts.Time_Series(ticker_bloomberg, 'PX_LAST', print_status=False)
        performance_series_full_rp   = ts.Time_Series(ticker_bloomberg, 'CHG_PCT_1D', print_status=False)
        performance_series_full_pg   = ts.Time_Series(ticker_bloomberg, 'TOT_RETURN_INDEX_GROSS_DVDS', print_status=False)
        performance_series_full_rg   = ts.Time_Series(ticker_bloomberg, 'DAY_TO_DAY_TOT_RETURN_GROSS_DVDS', print_status=False)
        performance_series_full_pn   = ts.Time_Series(ticker_bloomberg, 'TOT_RETURN_INDEX_NET_DVDS', print_status=False)
        performance_series_full_rn   = ts.Time_Series(ticker_bloomberg, 'DAY_TO_DAY_TOT_RETURN_NET_DVDS', print_status=False)
        performance_series_full_list = [performance_series_full_pp, performance_series_full_rp, performance_series_full_pg, performance_series_full_rg, performance_series_full_pn, performance_series_full_rn]
        # Performance series Available
        performance_series_available_pp   = ts.Time_Series(ticker_bloomberg, 'PX_LAST', date_start=available_data_date_min , date_end=available_data_date_max, print_status=False)
        performance_series_available_rp   = ts.Time_Series(ticker_bloomberg, 'CHG_PCT_1D', date_start=available_data_date_min , date_end=available_data_date_max, print_status=False)
        performance_series_available_pg   = ts.Time_Series(ticker_bloomberg, 'TOT_RETURN_INDEX_GROSS_DVDS', date_start=available_data_date_min , date_end=available_data_date_max, print_status=False)
        performance_series_available_rg   = ts.Time_Series(ticker_bloomberg, 'DAY_TO_DAY_TOT_RETURN_GROSS_DVDS', date_start=available_data_date_min , date_end=available_data_date_max, print_status=False)
        performance_series_available_pn   = ts.Time_Series(ticker_bloomberg, 'TOT_RETURN_INDEX_NET_DVDS', date_start=available_data_date_min , date_end=available_data_date_max, print_status=False)
        performance_series_available_rn   = ts.Time_Series(ticker_bloomberg, 'DAY_TO_DAY_TOT_RETURN_NET_DVDS', date_start=available_data_date_min , date_end=available_data_date_max, print_status=False)
        performance_series_available_list = [performance_series_available_pp, performance_series_available_rp, performance_series_available_pg, performance_series_available_rg, performance_series_available_pn, performance_series_available_rn]
        # Prices
        pp_data_full_df      = pd.DataFrame(performance_series_full_pp.prices_srs)
        pp_data_available_df = pp_data_full_df[(pp_data_full_df.index >= available_data_date_min) & (pp_data_full_df.index <= available_data_date_max)]
        # Returns
        returns_full_df            = pd.DataFrame(index=pd.date_range(performance_series_full_pp.date_min, performance_series_full_pp.date_max), columns=[performance_field_type for performance_field_type in cfg.PERFORMANCE_FIELDS_TYPES_DICT.values()])
        returns_full_df.index.name = 'date'
        returns_available_df       = returns_full_df[(returns_full_df.index >= available_data_date_min) & (returns_full_df.index <= available_data_date_max)]
        # 'Full'
        for performance_series_full in performance_series_full_list:
            performance_series_full.msg_data_df_empty = ''
            if performance_series_full.exists:
                join_full_df                                                           = pd.DataFrame(index=returns_full_df.index).join(performance_series_full.returns_srs)
                join_full_df.columns                                                   = [performance_series_full.performance_field_type]
                returns_full_df.loc[:, performance_series_full.performance_field_type] = join_full_df
        # 'Available'
        for performance_series_available in performance_series_available_list:
            performance_series_available.msg_data_df_empty = ''
            if performance_series_available.exists:
                join_available_df                                                                = pd.DataFrame(index=returns_available_df.index).join(performance_series_available.returns_srs)
                join_available_df.columns                                                        = [performance_series_available.performance_field_type]
                returns_available_df.loc[:, performance_series_available.performance_field_type] = join_available_df
        # Complete return data
        returns_full_df              = returns_full_df.fillna(0)
        returns_available_df         = returns_available_df.fillna(0)
        returns_full_df.iloc[0]      = 0
        returns_available_df.iloc[0] = 0
        # Cumulated returns
        cumulated_returns_index_full_df      = returns_full_df.add(1).cumprod()
        cumulated_returns_index_available_df = returns_available_df.add(1).cumprod()
        cumulated_returns_index_full_df      = cumulated_returns_index_full_df[cumulated_returns_index_full_df.index.dayofweek < 5]
        cumulated_returns_index_available_df = cumulated_returns_index_available_df[cumulated_returns_index_available_df.index.dayofweek < 5]
        # Metrics
        metrics_fields_list          = ['DATE_MIN',
                                        'DATE_MAX',
                                        'RETMIN',
                                        'RETMAX',
                                        'EXPRETMINPA',
                                        'EXPRETMAXPA',
                                        'EXPRETAMEANPA',
                                        'RETPCTPOS',
                                        'RETPCTNEG',
                                        'RETPCTPOSPA',
                                        'RETPCTNEGPA',
                                        'EXPRETSTDPA',
                                        'EXPSRPA',
                                        'MDD']
        metrics_df_columns_list      = [field + '_' +  performance_series_full.performance_field_type for field in metrics_fields_list for performance_series_full in performance_series_full_list]
        metrics_df                   = pd.DataFrame(columns = ['asset_id'] + metrics_df_columns_list)
        metrics_df.at[0, 'asset_id'] = asset_id
        metrics_df['asset_id']       = metrics_df['asset_id'].astype(int)
        for performance_series_full in performance_series_full_list:
            metrics_df['DATE_MIN_' + performance_series_full.performance_field_type]      = performance_series_full.date_min.date() if performance_series_full.exists else None
            metrics_df['DATE_MAX_' + performance_series_full.performance_field_type]      = performance_series_full.date_max.date() if performance_series_full.exists else None
            metrics_df['RETMIN_' + performance_series_full.performance_field_type]        = performance_series_full.RETMIN() if performance_series_full.exists else None
            metrics_df['RETMAX_' + performance_series_full.performance_field_type]        = performance_series_full.RETMAX() if performance_series_full.exists else None
            metrics_df['EXPRETMINPA_' + performance_series_full.performance_field_type]   = performance_series_full.EXPRETMINPA() if performance_series_full.exists else None
            metrics_df['EXPRETMAXPA_' + performance_series_full.performance_field_type]   = performance_series_full.EXPRETMAXPA() if performance_series_full.exists else None
            metrics_df['EXPRETAMEANPA_' + performance_series_full.performance_field_type] = performance_series_full.EXPRETAMEANPA() if performance_series_full.exists else None
            metrics_df['RETPCTPOS_' + performance_series_full.performance_field_type]     = performance_series_full.RETPCTPOS() if performance_series_full.exists else None
            metrics_df['RETPCTNEG_' + performance_series_full.performance_field_type]     = performance_series_full.RETPCTNEG() if performance_series_full.exists else None
            metrics_df['RETPCTPOSPA_' + performance_series_full.performance_field_type]   = performance_series_full.RETPCTPOSPA() if performance_series_full.exists else None
            metrics_df['RETPCTNEGPA_' + performance_series_full.performance_field_type]   = performance_series_full.RETPCTNEGPA() if performance_series_full.exists else None
            metrics_df['EXPRETSTDPA_' + performance_series_full.performance_field_type]   = performance_series_full.EXPRETSTDPA() if performance_series_full.exists else None
            metrics_df['EXPSRPA_' + performance_series_full.performance_field_type]       = performance_series_full.EXPSRPA() if performance_series_full.exists else None
            metrics_df['MDD_' + performance_series_full.performance_field_type]           = performance_series_full.MDD() if performance_series_full.exists else None
        # Update cfg.DATABASE
        if UPDATE_SQL:
            metrics_df.to_sql('timeseries_metrics', cfg.DATABASE, if_exists='append', index=False)
        # Create Charts
        if SAVE_CHARTS or OPEN_CHARTS:
            #%%###########################################################################
            # Packages                   
            ##############################################################################
            import webbrowser
            import math
            from bokeh.layouts import column
            from bokeh.models import ColumnDataSource, RangeTool, HoverTool, BoxEditTool, Label, NumeralTickFormatter, DatetimeTickFormatter, PointDrawTool, FreehandDrawTool
            from bokeh.models.widgets import DataTable, TableColumn, DateFormatter, NumberFormatter, StringFormatter
            from bokeh.plotting import figure, save
            #%%###########################################################################
            # Parameters                   
            ##############################################################################
            # Settings for size 28" Samsung monitor in MSEdge so that 3 charts are filling the screen and table is below: width = 2100, height = 1080
            width_charts_column_1 = 2100
            width_tables_column_1 = 1835
            # width_column_2 = 1000
            height_row_1 = 625
            height_row_2 = 225
            height_row_3 = 225
            height_row_4 = 200
            #%%###########################################################################
            # Functions                   
            ##############################################################################
            """
            def find_yc_max(chart_index_y_max):
                if chart_index_y_max > 0:
                    x10    = max(1, math.floor(math.log10(chart_index_y_max)) + 1)
                    tick   = max(1, 10 ** (x10-1))
                    number = math.floor(chart_index_y_max / (10 ** x10))
                    digits = chart_index_y_max / (10 ** x10) - number
                    next_x = (number + 1) * 10 ** x10
                    if digits >= 0.5:
                        delta = next_x - chart_index_y_max
                        if delta >= tick:
                            yc_max = next_x
                        else:
                            yc_max = next_x + tick
                    else:
                        yc_max    = (math.ceil(chart_index_y_max / 10 ** (x10-1)) + 1) * 10 ** (x10-1) if chart_index_y_max / (10 ** (x10-1)) % 1 == 0.5 else round(chart_index_y_max / 10 ** (x10-1)) * 10 ** (x10-1) + tick
                else:
                    yc_max = math.ceil(chart_index_y_max)
                return yc_max
            """
            def find_chart_index_yc_min_log(chart_index_y_min):
                if chart_index_y_min == 0:
                    chart_index_yc_min_log = 0
                else:
                    zero_count = 0
                    while int(chart_index_y_min) == 0:
                        zero_count += 1
                        chart_index_y_min *= 10
                    chart_index_yc_min_log = 10 ** (-zero_count)
                return chart_index_yc_min_log
            #%%###########################################################################
            # Start                   
            ##############################################################################
            data_category_index  = 0
            for cumulated_returns_index_df in [cumulated_returns_index_full_df, cumulated_returns_index_available_df]:
                #%%###########################################################################
                # Data                   
                ##############################################################################
                # Data : General
                chart_title             = f"[{cfg.DATA_CATEGORIES_LIST[data_category_index]}] [{asset_id}]\n[{asset_superclass}]\n[{ticker_bloomberg}]\n{asset_name}"
                file_title              = f"[{cfg.DATA_CATEGORIES_LIST[data_category_index]}] [{asset_superclass}] [{ticker_bloomberg}] [{asset_id}] {asset_name}"
                performance_series_list = performance_series_full_list if cfg.DATA_CATEGORIES_LIST[data_category_index] == 'Full' else performance_series_available_list
                performance_series_pp   = performance_series_full_pp if cfg.DATA_CATEGORIES_LIST[data_category_index] == 'Full' else performance_series_available_pp
                performance_series_rp   = performance_series_full_rp if cfg.DATA_CATEGORIES_LIST[data_category_index] == 'Full' else performance_series_available_rp
                performance_series_pg   = performance_series_full_pg if cfg.DATA_CATEGORIES_LIST[data_category_index] == 'Full' else performance_series_available_pg
                performance_series_rg   = performance_series_full_rg if cfg.DATA_CATEGORIES_LIST[data_category_index] == 'Full' else performance_series_available_rg
                performance_series_pn   = performance_series_full_pn if cfg.DATA_CATEGORIES_LIST[data_category_index] == 'Full' else performance_series_available_pn
                performance_series_rn   = performance_series_full_rn if cfg.DATA_CATEGORIES_LIST[data_category_index] == 'Full' else performance_series_available_rn
                returns_srs_pp          = returns_full_df[['pp']] if cfg.DATA_CATEGORIES_LIST[data_category_index] == 'Full' else returns_available_df[['pp']]
                # Data : Chart Index
                chart_index_data       = ColumnDataSource(data=cumulated_returns_index_df)
                chart_index_y_min      = cumulated_returns_index_df.min().min()
                chart_index_y_max      = cumulated_returns_index_df.max().max()
                chart_index_yc_min_log = find_chart_index_yc_min_log(chart_index_y_min)
                chart_index_yc_max_log = 10 ** max(1, math.floor(math.log10(chart_index_y_max)) + 1)
                # Data : Chart Price
                prices_data_df     = pp_data_full_df if cfg.DATA_CATEGORIES_LIST[data_category_index] == 'Full' else pp_data_available_df
                distance_maxmin_pp = prices_data_df.max().max() - prices_data_df.min().min()
                chart_price_data   = ColumnDataSource(data=prices_data_df)
                chart_price_y_min  = prices_data_df.min().min() - 0.25 * distance_maxmin_pp 
                chart_price_y_max  = prices_data_df.max().max() + 0.25 * distance_maxmin_pp
                # Data : Chart Returns
                distance_maxmin_ret_pp    = returns_srs_pp.max().max() - returns_srs_pp.min().min()
                chart_price_returns_data  = ColumnDataSource(data=returns_srs_pp)
                chart_price_returns_y_min = returns_srs_pp.min().min() - 0.25 * distance_maxmin_ret_pp 
                chart_price_returns_y_max = returns_srs_pp.max().max() + 0.25 * distance_maxmin_ret_pp
                # Data : Chart Table
                chart_table_df            = pd.DataFrame(columns=metrics_fields_list, index=cfg.PERFORMANCE_FIELDS_TYPES_DICT.keys())
                chart_table_df.index.name = 'Field'
                for performance_series in performance_series_list:
                    if performance_series.exists:
                        chart_table_df.at[performance_series.field, 'DATE_MIN']      = performance_series.date_min.date() + pd.tseries.offsets.BDay(1) if performance_series.series_type == 'return' else performance_series.date_min.date()
                        chart_table_df.at[performance_series.field, 'DATE_MAX']      = performance_series.date_max.date()
                        chart_table_df.at[performance_series.field, 'RETMIN']        = performance_series.RETMIN()
                        chart_table_df.at[performance_series.field, 'RETMAX']        = performance_series.RETMAX()
                        chart_table_df.at[performance_series.field, 'EXPRETMINPA']   = performance_series.EXPRETMINPA()
                        chart_table_df.at[performance_series.field, 'EXPRETMAXPA']   = performance_series.EXPRETMAXPA()
                        chart_table_df.at[performance_series.field, 'EXPRETAMEANPA'] = performance_series.EXPRETAMEANPA()
                        chart_table_df.at[performance_series.field, 'RETPCTPOS']     = performance_series.RETPCTPOS()
                        chart_table_df.at[performance_series.field, 'RETPCTNEG']     = performance_series.RETPCTNEG()
                        chart_table_df.at[performance_series.field, 'RETPCTPOSPA']   = performance_series.RETPCTPOSPA()
                        chart_table_df.at[performance_series.field, 'RETPCTNEGPA']   = performance_series.RETPCTNEGPA()
                        chart_table_df.at[performance_series.field, 'EXPRETSTDPA']   = performance_series.EXPRETSTDPA()
                        chart_table_df.at[performance_series.field, 'EXPSRPA']       = performance_series.EXPSRPA()
                        chart_table_df.at[performance_series.field, 'MDD']           = performance_series.MDD()
                chart_table_df      = chart_table_df.reset_index()
                chart_table_data    = ColumnDataSource(chart_table_df)
                chart_table_columns = [TableColumn(field='Field', title='Field', formatter=StringFormatter(font_style='bold', text_align='right')),
                                       TableColumn(field='DATE_MIN', title='DATE_MIN', formatter=DateFormatter(text_align='center')),
                                       TableColumn(field='DATE_MAX', title='DATE_MAX', formatter=DateFormatter(text_align='center')),
                                       TableColumn(field='RETMIN', title='RETMIN', formatter=NumberFormatter(format='0.00%', text_align='center')),
                                       TableColumn(field='RETMAX', title='RETMAX', formatter=NumberFormatter(format='0.00%', text_align='center')),
                                       TableColumn(field='EXPRETMINPA', title='EXPRETMINPA', formatter=NumberFormatter(format='0.00%', text_align='center')),
                                       TableColumn(field='EXPRETMAXPA', title='EXPRETMAXPA', formatter=NumberFormatter(format='0.00%', text_align='center')),
                                       TableColumn(field='EXPRETAMEANPA', title='EXPRETAMEANPA', formatter=NumberFormatter(format='0.00%', text_align='center')),
                                       TableColumn(field='RETPCTPOS', title='RETPCTPOS', formatter=NumberFormatter(format='0%', text_align='center')),
                                       TableColumn(field='RETPCTNEG', title='RETPCTNEG', formatter=NumberFormatter(format='0%', text_align='center')),
                                       TableColumn(field='RETPCTPOSPA', title='RETPCTPOSPA', formatter=NumberFormatter(format='0%', text_align='center')),
                                       TableColumn(field='RETPCTNEGPA', title='RETPCTNEGPA', formatter=NumberFormatter(format='0%', text_align='center')),
                                       TableColumn(field='EXPRETSTDPA', title='EXPRETSTDPA', formatter=NumberFormatter(format='0.00%', text_align='center')),
                                       TableColumn(field='EXPSRPA', title='EXPSRPA', formatter=NumberFormatter(format='0.00', text_align='center')),
                                       TableColumn(field='MDD', title='MDD', formatter=NumberFormatter(format='0.00%', text_align='center'))]
                #%%###########################################################################
                # Figures                   
                ##############################################################################
                # Figures : Chart Index
                chart_index = figure(width            = width_charts_column_1,
                                     height           = height_row_1,
                                     sizing_mode      = 'fixed',
                                     title            = chart_title,
                                     y_axis_label     = 'Cumulated Return Index',
                                     x_axis_type      = 'datetime',
                                     y_axis_type      = 'log',
                                     x_range          = (cumulated_returns_index_df.index[0], cumulated_returns_index_df.index[-1]),
                                     y_range          = (chart_index_yc_min_log, chart_index_yc_max_log),
                                     tools            = "pan, crosshair, wheel_zoom, ywheel_zoom, reset, save",
                                     active_drag      = 'pan',
                                     active_scroll    = 'wheel_zoom',
                                     active_tap       = None,
                                     active_inspect   = 'auto',
                                     active_multi     = None,
                                     toolbar_location = 'left')
                # Figures : Chart Price
                chart_price = figure(width            = width_charts_column_1,
                                     height           = height_row_2,
                                     sizing_mode      = 'fixed',
                                     y_axis_label     = 'PX_LAST',
                                     x_axis_type      = 'datetime',
                                     y_range          = (chart_price_y_min, chart_price_y_max),
                                     tools            = "pan, wheel_zoom, ywheel_zoom, reset, save",
                                     active_drag      = None,
                                     active_scroll    = None,
                                     active_tap       = None,
                                     active_inspect   = 'auto',
                                     active_multi     = None,
                                     toolbar_location = 'left')
                # Figures : Chart Returns
                chart_returns = figure(width            = width_charts_column_1,
                                       height           = height_row_3,
                                       sizing_mode      = 'fixed',
                                       y_axis_label     = 'Return',
                                       x_axis_type      = 'datetime',
                                       y_range          = (chart_price_returns_y_min, chart_price_returns_y_max),
                                       tools            = "pan, wheel_zoom, ywheel_zoom, reset, save",
                                       active_drag      = None,
                                       active_scroll    = None,
                                       active_tap       = None,
                                       active_inspect   = 'auto',
                                       active_multi     = None,
                                       toolbar_location = 'left')
                # Figures : Chart Table
                chart_table = DataTable(source         = chart_table_data,
                                        columns        = chart_table_columns,
                                        width          = width_tables_column_1,
                                        height         = height_row_4,
                                        sizing_mode    = 'fixed',
                                        index_header   = 'Instrument',
                                        index_position = None)
                #%%###########################################################################
                # Figure Format                   
                ##############################################################################
                # Figure Format : Chart Index
                chart_index.xaxis.formatter      = DatetimeTickFormatter(days = '%Y-%m-%d', months = '%Y-%m')
                chart_index.yaxis.formatter      = NumeralTickFormatter(format=',.00')
                chart_index.title.text_color     = '#1f77b4'
                chart_index.title.text_font_size = '15px'
                # Figure Format : Chart Price
                chart_price.xaxis.formatter = DatetimeTickFormatter(days = '%Y-%m-%d', months = '%Y-%m')
                chart_price.yaxis.formatter = NumeralTickFormatter(format=',.00%') if performance_series_pp.series_type == 'rate' else NumeralTickFormatter(format=',.00')
                # Figure Format : Chart Returns
                chart_returns.xaxis.formatter = DatetimeTickFormatter(days = '%Y-%m-%d', months = '%Y-%m')
                chart_returns.yaxis.formatter = NumeralTickFormatter(format=',.00%')
                # Figure Format : Chart Table
                #%%###########################################################################
                # Figure Glyphs                   
                ##############################################################################
                # Figure Glyphs : Chart Index
                chart_index_line_rn = chart_index.line(x='date', y='rn', source=chart_index_data, line_width=2, line_alpha=1, color='#F68D8A', legend_label='DAY_TO_DAY_TOT_RETURN_NET_DVDS') if performance_series_rn.exists else None
                chart_index_line_pn = chart_index.line(x='date', y='pn', source=chart_index_data, line_width=2, line_alpha=1, color='#E71712', legend_label='TOT_RETURN_INDEX_NET_DVDS') if performance_series_pn.exists else None
                chart_index_line_rg = chart_index.line(x='date', y='rg', source=chart_index_data, line_width=2, line_alpha=1, color='#70C1B3', legend_label='DAY_TO_DAY_TOT_RETURN_GROSS_DVDS') if performance_series_rg.exists else None
                chart_index_line_pg = chart_index.line(x='date', y='pg', source=chart_index_data, line_width=2, line_alpha=1, color='#42988A', legend_label='TOT_RETURN_INDEX_GROSS_DVDS') if performance_series_pg.exists else None
                chart_index_line_rp = chart_index.line(x='date', y='rp', source=chart_index_data, line_width=2, line_alpha=1, color='#7FBEE9', legend_label='CHG_PCT_1D') if performance_series_rp.exists else None
                chart_index_line_pp = chart_index.line(x='date', y='pp', source=chart_index_data, line_width=2, line_alpha=1, color='#1f77b4', legend_label='PX_LAST') if performance_series_pp.exists else None
                # Figure Glyphs : Chart Price
                chart_price_line_pp = chart_price.line(x='date', y='PX_LAST', source=chart_price_data, line_width=2, line_alpha=1, color='#1f77b4')
                # Figure Glyphs : Chart Returns
                chart_returns_retbars_pp = chart_returns.vbar(x='date', top='pp', width=2, source=chart_price_returns_data, color='#1f77b4')
                chart_returns_retline_pp = chart_returns.line(x='date', y='pp', source=chart_price_returns_data, line_alpha=0)
                # Figure Glyphs : Chart Table
                #%%###########################################################################
                # Figure Annotations                   
                ##############################################################################
                # Figure Annotations : Chart Index
                chart_index_annotation_rn = Label(x=cumulated_returns_index_df.index.max(), y=cumulated_returns_index_df['rn'][-1], text=f"{cumulated_returns_index_df['rn'][-1]:,.2f}", x_offset=3, text_font_style='bold', text_font_size='10pt', text_color='#F68D8A') if performance_series_rn.exists else None
                chart_index_annotation_pn = Label(x=cumulated_returns_index_df.index.max(), y=cumulated_returns_index_df['pn'][-1], text=f"{cumulated_returns_index_df['pn'][-1]:,.2f}", x_offset=3, text_font_style='bold', text_font_size='10pt', text_color='#E71712') if performance_series_pn.exists else None
                chart_index_annotation_rg = Label(x=cumulated_returns_index_df.index.max(), y=cumulated_returns_index_df['rg'][-1], text=f"{cumulated_returns_index_df['rg'][-1]:,.2f}", x_offset=3, text_font_style='bold', text_font_size='10pt', text_color='#70C1B3') if performance_series_rg.exists else None
                chart_index_annotation_pg = Label(x=cumulated_returns_index_df.index.max(), y=cumulated_returns_index_df['pg'][-1], text=f"{cumulated_returns_index_df['pg'][-1]:,.2f}", x_offset=3, text_font_style='bold', text_font_size='10pt', text_color='#42988A') if performance_series_pg.exists else None
                chart_index_annotation_rp = Label(x=cumulated_returns_index_df.index.max(), y=cumulated_returns_index_df['rp'][-1], text=f"{cumulated_returns_index_df['rp'][-1]:,.2f}", x_offset=3, text_font_style='bold', text_font_size='10pt', text_color='#7FBEE9') if performance_series_rp.exists else None
                chart_index_annotation_pp = Label(x=cumulated_returns_index_df.index.max(), y=cumulated_returns_index_df['pp'][-1], text=f"{cumulated_returns_index_df['pp'][-1]:,.2f}", x_offset=3, text_font_style='bold', text_font_size='10pt', text_color='#1f77b4') if performance_series_pp.exists else None
                chart_index.add_layout(chart_index_annotation_rn, 'right') if performance_series_rn.exists else None
                chart_index.add_layout(chart_index_annotation_pn, 'right') if performance_series_pn.exists else None
                chart_index.add_layout(chart_index_annotation_rg, 'right') if performance_series_rg.exists else None
                chart_index.add_layout(chart_index_annotation_pg, 'right') if performance_series_pg.exists else None
                chart_index.add_layout(chart_index_annotation_rp, 'right') if performance_series_rp.exists else None
                chart_index.add_layout(chart_index_annotation_pp, 'right') if performance_series_pp.exists else None
                # Figure Annotations : Chart Price
                chart_price_annotation_max_pp  = Label(x=prices_data_df['PX_LAST'].idxmax(), y=prices_data_df['PX_LAST'].max(), text=f"{prices_data_df['PX_LAST'].max():,.2%}" if performance_series_pp.series_type == 'rate' else f"{prices_data_df['PX_LAST'].max():,.2f}", x_offset=3, y_offset=10, text_font_style='normal', text_font_size='8pt', text_color='green')
                chart_price_annotation_min_pp  = Label(x=prices_data_df['PX_LAST'].idxmin(), y=prices_data_df['PX_LAST'].min(), text=f"{prices_data_df['PX_LAST'].min():,.2%}" if performance_series_pp.series_type == 'rate' else f"{prices_data_df['PX_LAST'].min():,.2f}", x_offset=3, y_offset=-10, text_font_style='normal', text_font_size='8pt', text_color='red')
                chart_price_annotation_last_pp = Label(x=prices_data_df['PX_LAST'].index[-1], y=prices_data_df['PX_LAST'][-1], text=f"{prices_data_df['PX_LAST'][-1]:,.2%}" if performance_series_pp.series_type == 'rate' else f"{prices_data_df['PX_LAST'][-1]:,.2f}", x_offset=3, text_font_style='normal', text_font_size='8pt', text_color='#1f77b4')
                chart_price.add_layout(chart_price_annotation_max_pp, 'above')
                chart_price.add_layout(chart_price_annotation_min_pp, 'below')
                chart_price.add_layout(chart_price_annotation_last_pp, 'right')
                # Figure Annotations : Chart Returns
                chart_returns_annotation_max_pp = Label(x=returns_srs_pp.idxmax().max(), y=returns_srs_pp.max().max(), text=f"{returns_srs_pp.max().max():+,.2%}", x_offset=-13, y_offset=3, text_font_size='8pt', text_color='green')
                chart_returns_annotation_min_pp = Label(x=returns_srs_pp.idxmin().min(), y=returns_srs_pp.min().min(), text=f"{returns_srs_pp.min().min():,.2%}", x_offset=-13, y_offset=-13, text_font_size='8pt', text_color='red')
                chart_returns.add_layout(chart_returns_annotation_max_pp)
                chart_returns.add_layout(chart_returns_annotation_min_pp)
                # Figure Annotations : Chart Table
                #%%###########################################################################
                # Legend                  
                ##############################################################################
                # Legend : Chart Index
                chart_index.legend.location              = 'top_left'
                chart_index.legend.click_policy          = 'hide'
                chart_index.legend.glyph_width           = 75
                chart_index.legend.label_text_font_size  = '12px'
                chart_index.legend.label_text_font_style = 'bold'
                chart_index.legend.background_fill_color = '#1f77b4'
                chart_index.legend.background_fill_alpha = 0.05
                # Legend : Chart Price
                # Legend : Chart Returns
                # Legend : Chart Table
                #%%###########################################################################
                # Tools                  
                ##############################################################################
                # Tools : Chart Index
                chart_index_hovertool_rn                  = HoverTool(tooltips   = [('Date', '@date{%F}'),
                                                                                    (f"{ticker_bloomberg} [CUMRET INDEX | DAY_TO_DAY_TOT_RETURN_NET_DVDS]", '@rn{,.00}')],
                                                                      formatters = {'@date': 'datetime'},
                                                                      renderers  = [chart_index_line_rn],
                                                                      mode       = 'vline') if performance_series_rn.exists else None
                chart_index_hovertool_pn                  = HoverTool(tooltips   = [('Date', '@date{%F}'),
                                                                                    (f"{ticker_bloomberg} [CUMRET INDEX | TOT_RETURN_INDEX_NET_DVDS]", '@pn{,.00}')],
                                                                      formatters = {'@date': 'datetime'},
                                                                      renderers  = [chart_index_line_pn],
                                                                      mode       = 'vline') if performance_series_pn.exists else None
                chart_index_hovertool_rg                  = HoverTool(tooltips   = [('Date', '@date{%F}'),
                                                                                    (f"{ticker_bloomberg} [CUMRET INDEX | DAY_TO_DAY_TOT_RETURN_GROSS_DVDS]", '@rg{,.00}')],
                                                                      formatters = {'@date': 'datetime'},
                                                                      renderers  = [chart_index_line_rg],
                                                                      mode       = 'vline') if performance_series_rg.exists else None
                chart_index_hovertool_pg                  = HoverTool(tooltips   = [('Date', '@date{%F}'),
                                                                                    (f"{ticker_bloomberg} [CUMRET INDEX | TOT_RETURN_INDEX_GROSS_DVDS]", '@pg{,.00}')],
                                                                      formatters = {'@date': 'datetime'},
                                                                      renderers  = [chart_index_line_pg],
                                                                      mode       = 'vline') if performance_series_pg.exists else None
                chart_index_hovertool_rp                  = HoverTool(tooltips   = [('Date', '@date{%F}'),
                                                                                    (f"{ticker_bloomberg} [CUMRET INDEX | CHG_PCT_1D]", '@rp{,.00}')],
                                                                      formatters = {'@date': 'datetime'},
                                                                      renderers  = [chart_index_line_rp],
                                                                      mode       = 'vline') if performance_series_rp.exists else None
                chart_index_hovertool_pp                  = HoverTool(tooltips   = [('Date', '@date{%F}'),
                                                                                    (f"{ticker_bloomberg} [CUMRET INDEX | PX_LAST]", '@pp{,.00}')],
                                                                      formatters = {'@date': 'datetime'},
                                                                      renderers  = [chart_index_line_pp],
                                                                      mode       = 'vline') if performance_series_pp.exists else None
                chart_index_freehand_renderer             = chart_index.multi_line(line_width=4, color='#1f77b4', alpha=0.5)
                chart_index_freehanddrawtool              = FreehandDrawTool(renderers=[chart_index_freehand_renderer], num_objects=20)
                chart_index_point_renderer                = chart_index.scatter(color='#1f77b4')
                chart_index_pointdrawtool                 = PointDrawTool(renderers=[chart_index_point_renderer], empty_value='black')
                chart_index_box_renderer                  = chart_index.rect(line_color='#1f77b4', line_width=1, fill_color="#1f77b4", fill_alpha=0.05)
                chart_index_boxedittool                   = BoxEditTool(renderers=[chart_index_box_renderer])
                chart_index_range_tool                    = RangeTool(x_range=chart_index.x_range)
                chart_index_range_tool.overlay.fill_color = "#1f77b4"
                chart_index_range_tool.overlay.fill_alpha = 0.05
                for tool in [chart_index_hovertool_rn, chart_index_hovertool_pn, chart_index_hovertool_rg, chart_index_hovertool_pg, chart_index_hovertool_rp, chart_index_hovertool_pp, chart_index_boxedittool, chart_index_pointdrawtool, chart_index_freehanddrawtool]:
                    if tool:
                        chart_index.add_tools(tool)
                # Tools : Chart Price
                chart_price_hovertool_pp = HoverTool(tooltips   = [('Date', '@date{%F}'),
                                                                   (f"{ticker_bloomberg} [PX_LAST]", '@PX_LAST{,.00%}' if performance_series_pp.series_type == 'rate' else '@PX_LAST{,.00}')],
                                                     formatters = {'@date': 'datetime'},
                                                     renderers  = [chart_price_line_pp],
                                                     mode       = 'vline')
                chart_price.add_tools(chart_index_range_tool, chart_price_hovertool_pp)
                # Tools : Chart Returns
                chart_returns_hovertool_pp = HoverTool(tooltips   = [('Date', '@date{%F}'),
                                                                     (f"{ticker_bloomberg} [RETURN | PX_LAST]", '@pp{,.00%}')],
                                                       formatters = {'@date': 'datetime'},
                                                       renderers  = [chart_returns_retline_pp],
                                                       mode       = 'vline')
                chart_returns.add_tools(chart_index_range_tool, chart_returns_hovertool_pp)
                #%%###########################################################################
                # Execute                  
                ##############################################################################
                if SAVE_CHARTS:
                    PATH_EXPORT       = "D:/01_Projects/01_Trading_&_Investing/01_Python/Charting/04_Analysis/charting_2_datacheck"
                    file_export_path  = f"{PATH_EXPORT}/{cfg.DATA_CATEGORIES_LIST[data_category_index]}/{asset_class}"
                    file_export_path += f"/{asset_subclass_1}" if asset_subclass_1 else ''
                    file_export_path += f"/{asset_subclass_2}" if asset_subclass_2 else ''
                    if not os.path.isdir(file_export_path):
                        os.makedirs(file_export_path)
                    save(column(chart_index, chart_price, chart_returns, chart_table), filename = f"{file_export_path}/{file_title}.html", title=f"{file_title}", resources="cdn")                                                              
                if OPEN_CHARTS:
                    webbrowser.open_new_tab(f"{file_export_path}/{file_title}.html")
                data_category_index += 1
    cfg.logging.info(": SUCCESS!")
    