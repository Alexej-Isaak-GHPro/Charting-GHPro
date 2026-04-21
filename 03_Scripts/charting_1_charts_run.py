'''
File: charting_1_charts_run.py
Project: 03_Scripts
File Created: 2024-01-14 14:35:19
Author: Alexej Isaak

Last Modified: 2026-04-21 12:56:58
Modified By: Alexej Isaak

Copyright 2024 - 2025 Alexej Isaak
'''




if __name__ == '__main__':
    #%%##############################################################################################################################################################################################################################################################
    # 0. PACKAGES
    #################################################################################################################################################################################################################################################################
    # General
    import os
    import math
    import webbrowser
    from datetime import datetime
    from bokeh.plotting import figure, save
    from bokeh.layouts import column
    from bokeh.models import ColumnDataSource, RangeTool, HoverTool, BoxEditTool, Label, NumeralTickFormatter, DatetimeTickFormatter, PointDrawTool, FreehandDrawTool
    from bokeh.models.widgets import DataTable, TableColumn, DateFormatter, NumberFormatter, StringFormatter
    from bokeh.palettes import Category10
    # Custom
    import charting_1_charts_config as cfg
    import database_3_timeseries_class as ts # From PYTHONPATH -> "D:/01_Projects/01_Trading_&_Investing/01_Python/Database/03_Scripts"
    #%%##############################################################################################################################################################################################################################################################
    # 1. PARAMETERS
    #################################################################################################################################################################################################################################################################
    # PARAMETERS - MANUAL ###########################################################################################################################################################################################################################################
    FILE_TITLE     = None          # [None, str()]
    MODE           = 'performance' # ['timeseries', 'performance']
    DATE_START     = None          # ['YYYY-MM-DD', None]
    DATE_END       = '2025-12-31'  # ['YYYY-MM-DD', None]
    EUR_CONVERSION = True          # [True, False]
    # List of form [('ticker', 'field'), ...] -> 'ticker' and 'field' can be either the above defined variables or a chosen string -> first tuple should always be (TICKER_DATABASE, FIELD)
    # Fields : ['PX_LAST', 'PX_OPEN', 'PX_HIGH', 'PX_LOW', 'CHG_PCT_1D', 'TOT_RETURN_INDEX_GROSS_DVDS', 'DAY_TO_DAY_TOT_RETURN_GROSS_DVDS', 'TOT_RETURN_INDEX_NET_DVDS', 'DAY_TO_DAY_TOT_RETURN_NET_DVDS', 'PX_VOLUME', 'AVERAGE_BID_ASK_SPREAD', 'EARN_YLD', 'PE_RATIO', 'YIELD_TO_WORST', 'MODIFIED_DURATION']
    '''
    G FM UX EURAUD
    G FM UX EURCAD
    G FM UX EURCHF
    G FM UX EURCNY
    G FM UX EURGBP
    G FM UX EURINR
    G FM UX EURJPY
    G FM UX EURMXN
    G FM UX EURNZD
    '''
    TICKERS_FIELDS_TUPLES_LIST = [       
                                   ('YF SPYI.DE', 'PX_LAST'),
                                   ('IB SPYI', 'PX_LAST'),
                                  ]
    # PARAMETERS - AUTOMATIC ########################################################################################################################################################################################################################################
    TICKERS_FIELDS_TUPLES_LIST = sorted(set(TICKERS_FIELDS_TUPLES_LIST), key=TICKERS_FIELDS_TUPLES_LIST.index)  # Remove duplicate tuples
    TICKER_DATABASE            = TICKERS_FIELDS_TUPLES_LIST[0][0]                                               # First Bloomberg ticker (required for some functionality)
    FIELD                      = TICKERS_FIELDS_TUPLES_LIST[0][1]                                               # First field (required for some functionality)
    QUANTITY                   = 'single' if len(TICKERS_FIELDS_TUPLES_LIST) == 1 else 'multi'
    VALUES_ONLY                = True if MODE == 'timeseries' else False
    print()
    # PARAMETERS - CHECKS ###########################################################################################################################################################################################################################################
    if MODE == 'performance':
        performance_fields_check_list = []
        for ticker_field_tuple in TICKERS_FIELDS_TUPLES_LIST:
            if ticker_field_tuple[1] not in cfg.PERFORMANCE_FIELDS_TYPES_DICT.keys():
                performance_fields_check_list.append(ticker_field_tuple)
                print(f"Invalid field for performance chart : ('{ticker_field_tuple[0]}', '{ticker_field_tuple[1]}')")
        if performance_fields_check_list:
            exit(f"\n\tPlease change above stated fields to performance fields or set MODE to 'timeseries'!\n\n\t\tList of performance fields : {list(cfg.PERFORMANCE_FIELDS_TYPES_DICT.keys())}\n")
    #%%##############################################################################################################################################################################################################################################################
    # 2. FUNCTIONS
    #################################################################################################################################################################################################################################################################
    def find_chart_yc_min_log(chart_main_y_min):
        if chart_main_y_min == 0:
            chart_main_yc_min_log = 0
        else:
            zero_count = 0
            while int(chart_main_y_min) == 0:
                zero_count += 1
                chart_main_y_min *= 10
            chart_main_yc_min_log = 10 ** (-zero_count)
        return chart_main_yc_min_log
    #%%##############################################################################################################################################################################################################################################################
    # 3. SINGLE
    #################################################################################################################################################################################################################################################################
    if QUANTITY == 'single':
        time_series = ts.Time_Series(ticker_database  = TICKER_DATABASE,
                                       field             = FIELD,
                                       date_start        = DATE_START,
                                       date_end          = DATE_END,
                                       currency          = 'EUR' if EUR_CONVERSION else None,
                                       values_only       = VALUES_ONLY)
        time_series.PLOT()
    #%%##############################################################################################################################################################################################################################################################
    # 4. MULTI
    #################################################################################################################################################################################################################################################################
    if QUANTITY == 'multi':
        # MULTI - PARAMETERS ########################################################################################################################################################################################################################################
        dates_min_list = []
        dates_max_list = []
        for ticker_field_tuple in TICKERS_FIELDS_TUPLES_LIST:
            data_date_df       = cfg.pd.read_sql(sql       = f"SELECT date, {ticker_field_tuple[1]} FROM {cfg.DB_TIMESERIES_TABLE} WHERE ticker_database = '{ticker_field_tuple[0]}'",
                                                 con       = cfg.DATABASE,
                                                 index_col = 'date')
            data_date_df.index = cfg.pd.to_datetime(data_date_df.index)
            data_date_df.dropna(inplace=True)
            dates_min_list.append(data_date_df.index.min() - cfg.pd.tseries.offsets.BDay(1) if cfg.FIELD_TYPES_DICT[ticker_field_tuple[1]] == 'return' else data_date_df.index.min())
            dates_max_list.append(data_date_df.index.max())
        available_data_date_min = max(datetime.strptime(DATE_START, "%Y-%m-%d"), max(dates_min_list)) if DATE_START else max(dates_min_list)
        available_data_date_max = min(datetime.strptime(DATE_END, "%Y-%m-%d"), min(dates_max_list)) if DATE_END else min(dates_max_list)
        if available_data_date_min is cfg.pd.NaT or available_data_date_max is cfg.pd.NaT:
            exit(f"No data for MULTI settings: {TICKERS_FIELDS_TUPLES_LIST}\n\n\tPlease check fields and/or dates!\n")
        # MULTI - DATA ##############################################################################################################################################################################################################################################
        time_series_dict = {}
        for ticker_field_tuple in TICKERS_FIELDS_TUPLES_LIST:
            time_series                                         = ts.Time_Series(ticker_database  = ticker_field_tuple[0],
                                                                                 field             = ticker_field_tuple[1],
                                                                                 date_start        = available_data_date_min,
                                                                                 date_end          = available_data_date_max,
                                                                                 currency          = 'EUR' if EUR_CONVERSION else None,
                                                                                 values_only       = VALUES_ONLY)
            time_series.chart_instrument_name                   = f"{time_series.ticker_database} [{time_series.field}]"
            time_series_dict[time_series.chart_instrument_name] = time_series
        # MULTI - TIMESERIES ########################################################################################################################################################################################################################################
        if MODE == 'timeseries':
            # MULTI - TIMESERIES - PARAMETERS #######################################################################################################################################################################################################################
            chart_title           = f"[Multi - TimeSeries]\n{available_data_date_min.strftime('%Y-%m-%d')} | {available_data_date_max.strftime('%Y-%m-%d')}"
            file_title            = f"{datetime.today().strftime('%Y-%m-%d')}_Multi_Timeseries_{FILE_TITLE}" if FILE_TITLE else f"{datetime.today().strftime('%Y-%m-%d')}_Multi_Timeseries_{TICKER_DATABASE}_{FIELD}"
            width_charts_column_1 = 2100
            width_tables_column_1 = 1835
            height_row_1          = 625
            height_row_2          = 225
            height_row_3          = 200
            # MULTI - TIMESERIES - DATA #############################################################################################################################################################################################################################
            values_df            = cfg.pd.DataFrame(index=cfg.pd.date_range(available_data_date_min, available_data_date_max), columns=[time_series.chart_instrument_name for time_series in time_series_dict.values()])
            values_df.index.name = 'date'
            for time_series in time_series_dict.values():
                if time_series.exists:
                    join_df                                             = cfg.pd.DataFrame(index=values_df.index).join(time_series.values_srs)
                    join_df.columns                                     = [time_series.chart_instrument_name]
                    values_df.loc[:, time_series.chart_instrument_name] = join_df
            values_df = values_df.fillna(method='ffill')
            # MULTI - TIMESERIES - DATA : Chart Main
            chart_main_data              = ColumnDataSource(data=values_df)
            chart_main_distance_maxmin_y = values_df.max().max() - values_df.min().min()
            chart_main_yc_min            = values_df.min().min() - 0.25 * chart_main_distance_maxmin_y
            chart_main_yc_max            = values_df.max().max() + 0.25 * chart_main_distance_maxmin_y
            # MULTI - TIMESERIES - DATA : Chart Secondary
            chart_secondary_data              = ColumnDataSource(data=values_df)
            chart_secondary_distance_maxmin_y = values_df.max().max() - values_df.min().min()
            chart_secondary_yc_min            = values_df.min().min() - 0.25 * chart_secondary_distance_maxmin_y
            chart_secondary_yc_max            = values_df.max().max() + 0.25 * chart_secondary_distance_maxmin_y
            # MULTI - TIMESERIES - DATA : Chart Table
            chart_table_fields_list   = ['INSTRUMENT_INDEX',
                                         'FIELD'
                                         'TICKER',
                                         'DATE_MIN',
                                         'DATE_MAX',
                                         'MIN',
                                         'MAX',
                                         'MEDIAN',
                                         'MEAN',
                                         'STD']
            chart_table_df            = cfg.pd.DataFrame(columns=chart_table_fields_list, index=[chart_instrument_name for chart_instrument_name, time_series in time_series_dict.items() if time_series.exists])
            chart_table_df.index.name = 'INSTRUMENT'
            instrument_index          = 0
            for time_series in time_series_dict.values():
                if time_series.exists:
                    chart_table_df.at[time_series.chart_instrument_name, 'INSTRUMENT_INDEX']  = f"[{instrument_index + 1}]"
                    chart_table_df.at[time_series.chart_instrument_name, 'FIELD']             = time_series.field
                    chart_table_df.at[time_series.chart_instrument_name, 'TICKER']            = time_series.ticker_database
                    chart_table_df.at[time_series.chart_instrument_name, 'DATE_START']        = time_series.date_start.date()
                    chart_table_df.at[time_series.chart_instrument_name, 'DATE_END']          = time_series.date_end.date()
                    chart_table_df.at[time_series.chart_instrument_name, 'MIN']               = time_series.MIN()
                    chart_table_df.at[time_series.chart_instrument_name, 'MAX']               = time_series.MAX()
                    chart_table_df.at[time_series.chart_instrument_name, 'MEDIAN']            = time_series.MEDIAN()
                    chart_table_df.at[time_series.chart_instrument_name, 'MEAN']              = time_series.MEAN()
                    chart_table_df.at[time_series.chart_instrument_name, 'STD']               = time_series.STD()
                    chart_table_df.at[time_series.chart_instrument_name, 'DATE_MIN']          = time_series.date_min.date()
                    chart_table_df.at[time_series.chart_instrument_name, 'DATE_MAX']          = time_series.date_max.date()
                    instrument_index                                                         += 1
            chart_table_data    = ColumnDataSource(chart_table_df)
            chart_table_columns = [TableColumn(field='INSTRUMENT_INDEX', title='INSTRUMENT_INDEX', formatter=StringFormatter(text_align='center')),
                                   TableColumn(field='FIELD', title='FIELD', formatter=StringFormatter(text_align='center')),
                                   TableColumn(field='TICKER', title='TICKER', formatter=StringFormatter(font_style='bold', text_align='center')),
                                   TableColumn(field='DATE_START', title='DATE_START', formatter=DateFormatter(text_align='center')),
                                   TableColumn(field='DATE_END', title='DATE_END', formatter=DateFormatter(text_align='center')),
                                   TableColumn(field='MIN', title='MIN', formatter=NumberFormatter(format=",.00", text_align='center') if cfg.FIELD_TYPES_DICT[FIELD] == 'value' else NumberFormatter(format=",.00%", text_align='center')),
                                   TableColumn(field='MAX', title='MAX', formatter=NumberFormatter(format=",.00", text_align='center') if cfg.FIELD_TYPES_DICT[FIELD] == 'value' else NumberFormatter(format=",.00%", text_align='center')),
                                   TableColumn(field='MEDIAN', title='MEDIAN', formatter=NumberFormatter(format=",.00", text_align='center') if cfg.FIELD_TYPES_DICT[FIELD] == 'value' else NumberFormatter(format=",.00%", text_align='center')),
                                   TableColumn(field='MEAN', title='MEAN', formatter=NumberFormatter(format=",.00", text_align='center') if cfg.FIELD_TYPES_DICT[FIELD] == 'value' else NumberFormatter(format=",.00%", text_align='center')),
                                   TableColumn(field='STD', title='STD', formatter=NumberFormatter(format=",.00", text_align='center') if cfg.FIELD_TYPES_DICT[FIELD] == 'value' else NumberFormatter(format=",.00%", text_align='center')),
                                   TableColumn(field='DATE_MIN', title='DATE_MIN', formatter=DateFormatter(text_align='center')),
                                   TableColumn(field='DATE_MAX', title='DATE_MAX', formatter=DateFormatter(text_align='center'))]
            # MULTI - TIMESERIES - FIGURES ##########################################################################################################################################################################################################################
            # MULTI - TIMESERIES - FIGURES : Chart Main
            chart_main = figure(width            = width_charts_column_1,
                                height           = height_row_1,
                                sizing_mode      = 'fixed',
                                title            = chart_title,
                                x_axis_type      = 'datetime',
                                x_range          = (values_df.index[0], values_df.index[-1]),
                                y_range          = (chart_main_yc_min, chart_main_yc_max),
                                tools            = "pan, crosshair, wheel_zoom, ywheel_zoom, reset, save",
                                active_drag      = 'pan',
                                active_scroll    = 'wheel_zoom',
                                active_tap       = None,
                                active_inspect   = 'auto',
                                active_multi     = None,
                                toolbar_location = 'left')
            # MULTI - TIMESERIES - FIGURES : Chart Secondary
            chart_secondary = figure(width            = width_charts_column_1,
                                    height           = height_row_2,
                                    sizing_mode      = 'fixed',
                                    x_axis_type      = 'datetime',
                                    y_range          = (chart_secondary_yc_min, chart_secondary_yc_max),
                                    tools            = "pan, wheel_zoom, ywheel_zoom, reset, save",
                                    active_drag      = None,
                                    active_scroll    = None,
                                    active_tap       = None,
                                    active_inspect   = 'auto',
                                    active_multi     = None,
                                    toolbar_location = 'left')
            # MULTI - TIMESERIES - FIGURES : Chart Table
            chart_table = DataTable(source         = chart_table_data,
                                    columns        = chart_table_columns,
                                    width          = width_tables_column_1,
                                    height         = height_row_3,
                                    sizing_mode    = 'fixed',
                                    index_header   = 'INSTRUMENT',
                                    index_position = None)                       
            # MULTI - TIMESERIES - FORMAT ###########################################################################################################################################################################################################################
            # MULTI - TIMESERIES - FORMAT : Chart Main
            chart_main.xaxis.formatter      = DatetimeTickFormatter(days = '%Y-%m-%d', months = '%Y-%m')
            chart_main.yaxis.formatter      = NumeralTickFormatter(format=',.00') if cfg.FIELD_TYPES_DICT[FIELD] == 'value' else NumeralTickFormatter(format=',.00%')
            chart_main.title.text_color     = '#1f77b4'
            chart_main.title.text_font_size = '15px'
            # MULTI - TIMESERIES - FORMAT : Chart Secondary
            chart_secondary.xaxis.formatter = DatetimeTickFormatter(days = '%Y-%m-%d', months = '%Y-%m')
            chart_secondary.yaxis.formatter = NumeralTickFormatter(format=',.00') if cfg.FIELD_TYPES_DICT[FIELD] == 'value' else NumeralTickFormatter(format=',.00%')
            # MULTI - TIMESERIES - GLYPHS ###########################################################################################################################################################################################################################
            # MULTI - TIMESERIES - GLYPHS : Chart Main
            chart_main_glyphs_dict = {}
            instrument_index       = 0
            for time_series in time_series_dict.values():
                if time_series.exists: 
                    chart_main_glyphs_dict[time_series.chart_instrument_name] = chart_main.line(x='date', y=f"{time_series.chart_instrument_name}", source=chart_main_data, line_width=2, line_alpha=1, legend_label=f"[{instrument_index + 1}] [{time_series.field}] {time_series.asset_name}", color=Category10[10][instrument_index])
                    instrument_index += 1
            # MULTI - TIMESERIES - GLYPHS : Chart Secondary
            chart_secondary_glyphs_dict = {}
            instrument_index            = 0
            for time_series in time_series_dict.values():
                if time_series.exists: 
                    chart_secondary_glyphs_dict[time_series.chart_instrument_name] = chart_secondary.line(x='date', y=f"{time_series.chart_instrument_name}", source=chart_secondary_data, line_width=2, line_alpha=1, color=Category10[10][instrument_index])
                    instrument_index += 1
            # MULTI - TIMESERIES - ANNOTATIONS ######################################################################################################################################################################################################################
            # MULTI - TIMESERIES - ANNOTATIONS : Chart Main
            chart_main_annotations_dict = {}
            instrument_index            = 0
            for time_series in time_series_dict.values():
                if time_series.exists:
                    chart_main_annotations_dict[time_series.chart_instrument_name] = Label(x=values_df.index.max(), y=values_df[time_series.chart_instrument_name][-1], text=f"{values_df[time_series.chart_instrument_name][-1]:,.2f}" if cfg.FIELD_TYPES_DICT[time_series.field] == 'value' else f"{values_df[time_series.chart_instrument_name][-1]:,.2%}", x_offset=3, text_font_style='bold', text_font_size='10pt', text_color=Category10[10][instrument_index])
                    chart_main.add_layout(chart_main_annotations_dict[time_series.chart_instrument_name], 'right')
                    instrument_index += 1
            # MULTI - TIMESERIES - ANNOTATIONS : Chart Secondary
            chart_secondary_annotations_dict = {}
            instrument_index                 = 0
            for time_series in time_series_dict.values():
                if time_series.exists:
                    chart_secondary_annotations_dict[time_series.chart_instrument_name] = Label(x=values_df.index.max(), y=values_df[time_series.chart_instrument_name][-1], text=f"{values_df[time_series.chart_instrument_name][-1]:,.2f}" if cfg.FIELD_TYPES_DICT[time_series.field] == 'value' else f"{values_df[time_series.chart_instrument_name][-1]:,.2%}", x_offset=3, text_font_style='bold', text_font_size='10pt', text_color=Category10[10][instrument_index])
                    chart_secondary.add_layout(chart_secondary_annotations_dict[time_series.chart_instrument_name], 'right')
                    instrument_index += 1
            # MULTI - TIMESERIES - LEGEND ###########################################################################################################################################################################################################################
            # MULTI - TIMESERIES - LEGEND : Chart Main
            chart_main.legend.location              = 'top_left'
            chart_main.legend.click_policy          = 'hide'
            chart_main.legend.glyph_width           = 75
            chart_main.legend.label_text_font_size  = '12px'
            chart_main.legend.label_text_font_style = 'bold'
            chart_main.legend.background_fill_color = '#1f77b4'
            chart_main.legend.background_fill_alpha = 0.05
            # MULTI - TIMESERIES - TOOLS ############################################################################################################################################################################################################################
            # MULTI - TIMESERIES - TOOLS : Chart Main
            chart_main_hovertools_dict = {}
            for time_series in time_series_dict.values():
                chart_main_hovertools_dict[time_series.chart_instrument_name] = HoverTool(tooltips   = [('Date', '@date{%F}'),
                                                                                                        (f"{time_series.chart_instrument_name}", "@{"f'{time_series.chart_instrument_name}'"}{,.00}" if time_series.series_type == 'value' else "@{"f'{time_series.chart_instrument_name}'"}{,.00%}")],
                                                                                          formatters = {'@date': 'datetime'},
                                                                                          renderers  = [chart_main_glyphs_dict[time_series.chart_instrument_name]],
                                                                                          mode       = 'vline') if time_series.exists else None
            chart_main_freehand_renderer             = chart_main.multi_line(line_width=4, color='#1f77b4', alpha=0.5)
            chart_main_freehanddrawtool              = FreehandDrawTool(renderers=[chart_main_freehand_renderer], num_objects=20)
            chart_main_point_renderer                = chart_main.scatter(color='#1f77b4')
            chart_main_pointdrawtool                 = PointDrawTool(renderers=[chart_main_point_renderer], empty_value='black')
            chart_main_box_renderer                  = chart_main.rect(line_color='#1f77b4', line_width=1, fill_color="#1f77b4", fill_alpha=0.05)
            chart_main_boxedittool                   = BoxEditTool(renderers=[chart_main_box_renderer])
            chart_main_range_tool                    = RangeTool(x_range=chart_main.x_range)
            chart_main_range_tool.overlay.fill_color = "#1f77b4"
            chart_main_range_tool.overlay.fill_alpha = 0.05
            chart_main_tools_list                    = [chart_main_boxedittool, chart_main_pointdrawtool, chart_main_freehanddrawtool]
            for tool in chart_main_hovertools_dict.values():
                if tool:
                    chart_main_tools_list.append(tool)
            for tool in chart_main_tools_list:
                chart_main.add_tools(tool)
            # MULTI - TIMESERIES - TOOLS : Chart Secondary
            chart_secondary_hovertools_dict = {}
            for time_series in time_series_dict.values(): 
                chart_secondary_hovertools_dict[time_series.chart_instrument_name] = HoverTool(tooltips   = [('Date', '@date{%F}'),
                                                                                                             (f"{time_series.chart_instrument_name}", "@{"f'{time_series.chart_instrument_name}'"}{,.00}" if time_series.series_type == 'value' else "@{"f'{time_series.chart_instrument_name}'"}{,.00%}")],
                                                                                               formatters = {'@date': 'datetime'},
                                                                                               renderers  = [chart_secondary_glyphs_dict[time_series.chart_instrument_name]],
                                                                                               mode       = 'vline') if time_series.exists else None
            chart_secondary_tools_list = [chart_main_range_tool]
            for tool in chart_secondary_hovertools_dict.values():
                if tool:
                    chart_secondary_tools_list.append(tool)
            for tool in chart_secondary_tools_list:
                chart_secondary.add_tools(tool)
            # MULTI - TIMESERIES - EXECUTE ##########################################################################################################################################################################################################################
            file_export_path  = f"{cfg.PATH_EXPORT_CHARTS}"
            if not os.path.isdir(file_export_path):
                os.makedirs(file_export_path)
            save(column(chart_main, chart_secondary, chart_table), filename = f"{file_export_path}/{file_title}.html", title=f"{file_title}", resources="cdn")
            webbrowser.open_new_tab(f"{file_export_path}/{file_title}.html")
        # MULTI - PERFORMANCE #######################################################################################################################################################################################################################################
        if MODE == 'performance':
            # MULTI - PERFORMANCE - PARAMETERS ######################################################################################################################################################################################################################
            chart_title           = f"[Multi - Performance]\n{available_data_date_min.strftime('%Y-%m-%d')} | {available_data_date_max.strftime('%Y-%m-%d')}"
            file_title            = f"{datetime.today().strftime('%Y-%m-%d')}_Multi_Performance_{FILE_TITLE}" if FILE_TITLE else f"{datetime.today().strftime('%Y-%m-%d')}_Multi_Performance_{TICKER_DATABASE}_{FIELD}"
            width_charts_column_1 = 2100
            width_tables_column_1 = 1835
            height_row_1          = 450
            height_row_2          = 420
            height_row_3          = 200
            # MULTI - PERFORMANCE - DATA ############################################################################################################################################################################################################################
            returns_df            = cfg.pd.DataFrame(index=cfg.pd.date_range(available_data_date_min, available_data_date_max), columns=[time_series.chart_instrument_name for time_series in time_series_dict.values()])
            returns_df.index.name = 'date'
            for time_series in time_series_dict.values():
                if time_series.exists:
                    join_df                                              = cfg.pd.DataFrame(index=returns_df.index).join(time_series.returns_srs)
                    join_df.columns                                      = [time_series.chart_instrument_name]
                    returns_df.loc[:, time_series.chart_instrument_name] = join_df
            returns_df                 = returns_df.fillna(0)
            returns_df.iloc[0]         = 0
            cumulated_returns_index_df = returns_df.add(1).cumprod()
            cumulated_returns_index_df = cumulated_returns_index_df[cumulated_returns_index_df.index.dayofweek < 5]
            # MULTI - PERFORMANCE - DATA : Chart Main
            chart_main_data              = ColumnDataSource(data=cumulated_returns_index_df)
            chart_main_distance_maxmin_y = cumulated_returns_index_df.max().max() - cumulated_returns_index_df.min().min()
            chart_main_yc_min            = cumulated_returns_index_df.min().min() - 0.25 * chart_main_distance_maxmin_y
            chart_main_yc_max            = cumulated_returns_index_df.max().max() + 0.25 * chart_main_distance_maxmin_y
            # MULTI - PERFORMANCE - DATA : Chart Secondary
            chart_secondary_df         = cumulated_returns_index_df.copy()
            chart_secondary_data       = ColumnDataSource(data=chart_secondary_df)
            chart_secondary_yc_min_log = find_chart_yc_min_log(chart_secondary_df.min().min())
            chart_secondary_yc_max_log = 10 ** max(1, math.floor(math.log10(chart_secondary_df.max().max())) + 1)
            # MULTI - PERFORMANCE - DATA : Chart Table
            chart_table_fields_list   = ['INSTRUMENT_INDEX',
                                         'FIELD',
                                         'TICKER',
                                         'DATE_MIN',
                                         'DATE_MAX',
                                         'RETCUM',
                                         'MDD',
                                         'RETGMEANPA',
                                         'EXPRETAMEANPA',
                                         'EXPRETSTDPA',
                                         'EXPSRPA'
                                         'SRPA',
                                         'SR']
            chart_table_df            = cfg.pd.DataFrame(columns=chart_table_fields_list, index=[chart_instrument_name for chart_instrument_name in time_series_dict.keys()])
            chart_table_df.index.name = 'INSTRUMENT'
            instrument_index          = 0
            for time_series in time_series_dict.values():
                if time_series.exists:
                    chart_table_df.at[time_series.chart_instrument_name, 'INSTRUMENT_INDEX']  = f"[{instrument_index + 1}]"
                    chart_table_df.at[time_series.chart_instrument_name, 'FIELD']             = time_series.field
                    chart_table_df.at[time_series.chart_instrument_name, 'TICKER']            = time_series.ticker_database
                    chart_table_df.at[time_series.chart_instrument_name, 'DATE_START']        = time_series.date_start.date()
                    chart_table_df.at[time_series.chart_instrument_name, 'DATE_END']          = time_series.date_end.date()
                    chart_table_df.at[time_series.chart_instrument_name, 'RETCUM']            = time_series.RETCUM()
                    chart_table_df.at[time_series.chart_instrument_name, 'MDD']               = time_series.MDD()
                    chart_table_df.at[time_series.chart_instrument_name, 'RETGMEANPA']        = time_series.RETGMEANPA()
                    chart_table_df.at[time_series.chart_instrument_name, 'EXPRETAMEANPA']     = time_series.EXPRETAMEANPA()
                    chart_table_df.at[time_series.chart_instrument_name, 'EXPRETSTDPA']       = time_series.EXPRETSTDPA()
                    chart_table_df.at[time_series.chart_instrument_name, 'EXPSRPA']           = time_series.EXPSRPA()
                    chart_table_df.at[time_series.chart_instrument_name, 'SRPA']              = time_series.SRPA()
                    chart_table_df.at[time_series.chart_instrument_name, 'DATE_MIN']          = time_series.date_min.date()
                    chart_table_df.at[time_series.chart_instrument_name, 'DATE_MAX']          = time_series.date_max.date()
                    instrument_index                                                         += 1
            chart_table_data    = ColumnDataSource(chart_table_df)
            chart_table_columns = [TableColumn(field='INSTRUMENT_INDEX', title='INSTRUMENT_INDEX', formatter=StringFormatter(text_align='center')),
                                   TableColumn(field='FIELD', title='FIELD', formatter=StringFormatter(text_align='center')),
                                   TableColumn(field='TICKER', title='TICKER', formatter=StringFormatter(font_style='bold', text_align='center')),
                                   TableColumn(field='DATE_START', title='DATE_START', formatter=DateFormatter(text_align='center')),
                                   TableColumn(field='DATE_END', title='DATE_END', formatter=DateFormatter(text_align='center')),
                                   TableColumn(field='RETCUM', title='RETCUM', formatter=NumberFormatter(format=',.00%', text_align='center')),
                                   TableColumn(field='MDD', title='MDD', formatter=NumberFormatter(format=',.00%', text_align='center')),
                                   TableColumn(field='RETGMEANPA', title='RETGMEANPA', formatter=NumberFormatter(format=',.00%', text_align='center')),
                                   TableColumn(field='EXPRETAMEANPA', title='EXPRETAMEANPA', formatter=NumberFormatter(format=',.00%', text_align='center')),
                                   TableColumn(field='EXPRETSTDPA', title='EXPRETSTDPA', formatter=NumberFormatter(format=',.00%', text_align='center')),
                                   TableColumn(field='EXPSRPA', title='EXPSRPA', formatter=NumberFormatter(format=',.00', text_align='center')),
                                   TableColumn(field='SRPA', title='SRPA', formatter=NumberFormatter(format=',.00', text_align='center')),
                                   TableColumn(field='DATE_MIN', title='DATE_MIN', formatter=DateFormatter(text_align='center')),
                                   TableColumn(field='DATE_MAX', title='DATE_MAX', formatter=DateFormatter(text_align='center')),]
            # MULTI - PERFORMANCE - FIGURES #########################################################################################################################################################################################################################
            # MULTI - PERFORMANCE - FIGURES : Chart Main
            chart_main = figure(width            = width_charts_column_1,
                                height           = height_row_1,
                                sizing_mode      = 'fixed',
                                title            = chart_title,
                                y_axis_label     = 'Cumulated Return Index',
                                x_axis_type      = 'datetime',
                                x_range          = (cumulated_returns_index_df.index[0], cumulated_returns_index_df.index[-1]),
                                y_range          = (chart_main_yc_min, chart_main_yc_max),
                                tools            = "pan, crosshair, wheel_zoom, ywheel_zoom, reset, save",
                                active_drag      = 'pan',
                                active_scroll    = 'wheel_zoom',
                                active_tap       = None,
                                active_inspect   = 'auto',
                                active_multi     = None,
                                toolbar_location = 'left')
            # MULTI - PERFORMANCE - FIGURES : Chart Secondary
            chart_secondary = figure(width            = width_charts_column_1,
                                    height           = height_row_2,
                                    sizing_mode      = 'fixed',
                                    y_axis_label     = 'Cumulated Return Index (Log)',
                                    x_axis_type      = 'datetime',
                                    y_axis_type      = 'log',
                                    x_range          = (cumulated_returns_index_df.index[0], cumulated_returns_index_df.index[-1]),
                                    y_range          = (chart_secondary_yc_min_log, chart_secondary_yc_max_log),
                                    tools            = "pan, crosshair, wheel_zoom, ywheel_zoom, reset, save",
                                    active_drag      = 'pan',
                                    active_scroll    = 'wheel_zoom',
                                    active_tap       = None,
                                    active_inspect   = 'auto',
                                    active_multi     = None,
                                    toolbar_location = 'left')
            # MULTI - PERFORMANCE - FIGURES : Chart Table
            chart_table = DataTable(source         = chart_table_data,
                                    columns        = chart_table_columns,
                                    width          = width_tables_column_1,
                                    height         = height_row_3,
                                    sizing_mode    = 'fixed',
                                    index_header   = 'INSTRUMENT',
                                    index_position = None)                       
            # MULTI - PERFORMANCE - FORMAT ###########################################################################################################################################################################################################################
            # MULTI - PERFORMANCE - FORMAT : Chart Main
            chart_main.xaxis.formatter      = DatetimeTickFormatter(days = '%Y-%m-%d', months = '%Y-%m')
            chart_main.yaxis.formatter      = NumeralTickFormatter(format=',.00')
            chart_main.title.text_color     = '#1f77b4'
            chart_main.title.text_font_size = '15px'
             # MULTI - PERFORMANCE - FORMAT : Chart Secondary
            chart_main.xaxis.formatter      = DatetimeTickFormatter(days = '%Y-%m-%d', months = '%Y-%m')
            chart_main.yaxis.formatter      = NumeralTickFormatter(format=',.00')
            # MULTI - PERFORMANCE - GLYPHS ###########################################################################################################################################################################################################################
            # MULTI - PERFORMANCE - GLYPHS : Chart Main
            chart_main_glyphs_dict = {}
            instrument_index       = 0
            for time_series in time_series_dict.values():
                if time_series.exists: 
                    chart_main_glyphs_dict[time_series.chart_instrument_name] = chart_main.line(x='date', y=f"{time_series.chart_instrument_name}", source=chart_main_data, line_width=2, line_alpha=1, legend_label=f"[{instrument_index + 1}] [{cfg.PERFORMANCE_FIELDS_TYPES_DICT[time_series.field].upper()}] {time_series.asset_name}", color=Category10[10][instrument_index])
                    instrument_index += 1
            # MULTI - PERFORMANCE - GLYPHS : Chart Secondary
            chart_secondary_glyphs_dict = {}
            instrument_index            = 0
            for time_series in time_series_dict.values():
                if time_series.exists: 
                    chart_secondary_glyphs_dict[time_series.chart_instrument_name] = chart_secondary.line(x='date', y=f"{time_series.chart_instrument_name}", source=chart_secondary_data, line_width=2, line_alpha=1, legend_label=f"[{instrument_index + 1}] [{cfg.PERFORMANCE_FIELDS_TYPES_DICT[time_series.field].upper()}] {time_series.asset_name}", color=Category10[10][instrument_index])
                    instrument_index += 1
            # MULTI - PERFORMANCE - ANNOTATIONS ######################################################################################################################################################################################################################
            # MULTI - PERFORMANCE - ANNOTATIONS : Chart Main
            chart_main_annotations_dict = {}
            instrument_index            = 0
            for time_series in time_series_dict.values():
                if time_series.exists:                                                                                                                                                                 
                    chart_main_annotations_dict[time_series.chart_instrument_name] = Label(x=cumulated_returns_index_df.index.max(), y=cumulated_returns_index_df[time_series.chart_instrument_name][-1], text=f"{cumulated_returns_index_df[time_series.chart_instrument_name][-1]:,.2f}", x_offset=3, text_font_style='bold', text_font_size='10pt', text_color=Category10[10][instrument_index])
                    chart_main.add_layout(chart_main_annotations_dict[time_series.chart_instrument_name], 'right')
                    instrument_index += 1
            # MULTI - PERFORMANCE - ANNOTATIONS : Chart Secondary
            chart_secondary_annotations_dict = {}
            instrument_index                 = 0
            for time_series in time_series_dict.values():
                if time_series.exists:
                    chart_secondary_annotations_dict[time_series.chart_instrument_name] = Label(x=cumulated_returns_index_df.index.max(), y=cumulated_returns_index_df[time_series.chart_instrument_name][-1], text=f"{cumulated_returns_index_df[time_series.chart_instrument_name][-1]:,.2f}", x_offset=3, text_font_style='bold', text_font_size='10pt', text_color=Category10[10][instrument_index])
                    chart_secondary.add_layout(chart_secondary_annotations_dict[time_series.chart_instrument_name], 'right')
                    instrument_index += 1
            # MULTI - PERFORMANCE - LEGEND ###########################################################################################################################################################################################################################
            # MULTI - PERFORMANCE - LEGEND : Chart Main
            chart_main.legend.location              = 'top_left'
            chart_main.legend.click_policy          = 'hide'
            chart_main.legend.glyph_width           = 75
            chart_main.legend.label_text_font_size  = '12px'
            chart_main.legend.label_text_font_style = 'bold'
            chart_main.legend.background_fill_color = '#1f77b4'
            chart_main.legend.background_fill_alpha = 0.05
            # MULTI - PERFORMANCE - LEGEND : Chart Secondary
            chart_secondary.legend.location              = 'top_left'
            chart_secondary.legend.click_policy          = 'hide'
            chart_secondary.legend.glyph_width           = 75
            chart_secondary.legend.label_text_font_size  = '12px'
            chart_secondary.legend.label_text_font_style = 'bold'
            chart_secondary.legend.background_fill_color = '#1f77b4'
            chart_secondary.legend.background_fill_alpha = 0.05
            # MULTI - PERFORMANCE - TOOLS ############################################################################################################################################################################################################################
            # MULTI - PERFORMANCE - TOOLS : Chart Main
            chart_main_hovertools_dict = {}
            for time_series in time_series_dict.values():
                chart_main_hovertools_dict[time_series.chart_instrument_name] = HoverTool(tooltips   = [('Date', '@date{%F}'),
                                                                                                        (f"{time_series.chart_instrument_name}", "@{"f'{time_series.chart_instrument_name}'"}{,.00}")],
                                                                                          formatters = {'@date': 'datetime'},
                                                                                          renderers  = [chart_main_glyphs_dict[time_series.chart_instrument_name]],
                                                                                          mode       = 'vline') if time_series.exists else None
            chart_main_freehand_renderer = chart_main.multi_line(line_width=4, color='#1f77b4', alpha=0.5)
            chart_main_freehanddrawtool  = FreehandDrawTool(renderers=[chart_main_freehand_renderer], num_objects=20)
            chart_main_point_renderer    = chart_main.scatter(color='#1f77b4')
            chart_main_pointdrawtool     = PointDrawTool(renderers=[chart_main_point_renderer], empty_value='black')
            chart_main_box_renderer      = chart_main.rect(line_color='#1f77b4', line_width=1, fill_color="#1f77b4", fill_alpha=0.05)
            chart_main_boxedittool       = BoxEditTool(renderers=[chart_main_box_renderer])
            chart_main_tools_list        = [chart_main_boxedittool, chart_main_pointdrawtool, chart_main_freehanddrawtool]
            for tool in chart_main_hovertools_dict.values():
                if tool:
                    chart_main_tools_list.append(tool)
            for tool in chart_main_tools_list:
                chart_main.add_tools(tool)
            # MULTI - PERFORMANCE - TOOLS : Chart Secondary
            chart_secondary_hovertools_dict = {}
            for time_series in time_series_dict.values(): 
                chart_secondary_hovertools_dict[time_series.chart_instrument_name] = HoverTool(tooltips   = [('Date', '@date{%F}'),
                                                                                                             (f"{time_series.chart_instrument_name}", "@{"f'{time_series.chart_instrument_name}'"}{,.00}")],
                                                                                               formatters = {'@date': 'datetime'},
                                                                                               renderers  = [chart_secondary_glyphs_dict[time_series.chart_instrument_name]],
                                                                                               mode       = 'vline') if time_series.exists else None
            chart_secondary_freehand_renderer             = chart_secondary.multi_line(line_width=4, color='#1f77b4', alpha=0.5)
            chart_secondary_freehanddrawtool              = FreehandDrawTool(renderers=[chart_secondary_freehand_renderer], num_objects=20)
            chart_secondary_point_renderer                = chart_secondary.scatter(color='#1f77b4')
            chart_secondary_pointdrawtool                 = PointDrawTool(renderers=[chart_secondary_point_renderer], empty_value='black')
            chart_secondary_box_renderer                  = chart_secondary.rect(line_color='#1f77b4', line_width=1, fill_color="#1f77b4", fill_alpha=0.05)
            chart_secondary_boxedittool                   = BoxEditTool(renderers=[chart_secondary_box_renderer])
            chart_secondary_tools_list                    = [chart_secondary_boxedittool, chart_secondary_pointdrawtool, chart_secondary_freehanddrawtool]
            for tool in chart_secondary_hovertools_dict.values():
                if tool:
                    chart_secondary_tools_list.append(tool)
            for tool in chart_secondary_tools_list:
                chart_secondary.add_tools(tool)
            # MULTI - PERFORMANCE - EXECUTE ##########################################################################################################################################################################################################################
            file_export_path  = f"{cfg.PATH_EXPORT_CHARTS}"
            if not os.path.isdir(file_export_path):
                os.makedirs(file_export_path)
            save(column(chart_main, chart_secondary, chart_table), filename = f"{file_export_path}/{file_title}.html", title=f"{file_title}", resources="cdn")
            webbrowser.open_new_tab(f"{file_export_path}/{file_title}.html")
    print()