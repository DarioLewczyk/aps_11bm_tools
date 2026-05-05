# imports: {{{
from topas_tools.plotting.plotting_utils import GenericPlotter
from topas_tools.utils.topas_utils import UsefulUnicode
import numpy as np
#}}}
# TemplogPlotter: {{{
class TemplogPlotter(GenericPlotter, UsefulUnicode):
    # __init__: {{{
    def __init__(self, experiment_dict:dict = None, log:dict = None):
        self.log = log
        self.experiment_dict = experiment_dict 
        UsefulUnicode.__init__(self)
    #}}} 
    # plot_log: {{{
    def plot_log(self, log_idx:int = 0, plot_individual_scan_ranges:bool = True,   
            plot_temp:bool = True, plot_PID:bool = True, skiplines = 60, 
            plot_scan_ranges_on_setpoints:bool = True,
            *args, **kwargs):
        ''' 
        This will allow us to plot all of the useful data for a particular scan file

        log_idx: This is the index of the logfile in the log dictionary
        plot_individual_scan_ranges: This tells the code if you want to see the ranges over which data are collected
        plot_temp: Choose to plot the temperatures
        plot_PID: Choose to plot the PID values
        skiplines: This is to speed up the plotting... sets the data spacing
        plot_scan_ranges_on_setpoints: Tells the function to either plot the scan ranges on the setpoint curves or at 0.0
        '''
        # Get the data to plot the full temp log: {{{
        logfile = self.log[log_idx]['filename']
        log_entry = self.log[log_idx]['log_info']
        times_min = log_entry['times_min'][::skiplines]
        set_temps = log_entry['set_temps'][::skiplines]
        TC_As = log_entry['TC_As'][::skiplines]
        TC_Bs = log_entry['TC_Bs'][::skiplines]

        tcvs = log_entry['TCVs'][::skiplines]
        Ps = log_entry['Ps'][::skiplines]
        Is = log_entry['Is'][::skiplines]
        Ds = log_entry['Ds'][::skiplines]
        #}}} 
        # Plot temp: {{{
        if plot_temp:
            self.plot_data(times_min, set_temps, name = 'Set temp',
                    color = 'blue', mode = 'lines', title_text = logfile, 
                    xaxis_title = 'Time (min)', yaxis_title = 'Temperature',
                    *args, **kwargs)
            self.add_data_to_plot(times_min, TC_As, name = 'Thermocouple (A)', color = 'red', 
                    mode = 'lines', *args, **kwargs)
            self.add_data_to_plot(times_min, TC_Bs, name = 'Thermocouple (B)', color = 'orange', 
                    mode = 'lines', *args, **kwargs)
            self.add_data_to_plot(times_min, tcvs, name = 'TC Voltage', color = 'green', 
                    mode = 'lines', y3_title = 'Voltage', y3 = True, *args, **kwargs)
            # Individual scan ranges: {{{
            if plot_individual_scan_ranges:
                for key, entry in self.experiment_dict.items():
                    scan_log_info = entry['log_info']
                    try:
                        scan_log_idx = scan_log_info['log_idx'] # This is the log index corresponding to this scan  
                        passed = True
                    except:
                        passed = False
                    if passed:
                        if scan_log_idx == log_idx: 
                            scan_file = entry['filename']
                            user_name = entry['header_info']['filename']
                            #print(f'Scan: {scan_file} ({user_name}) is in this logfile IDX ({log_idx})')
                            # Now, we know that the scan file we are looking at is associated with this log
                            scan_info = scan_log_info['scan_info']
                            scan_times = scan_info['times_min'] # This gives us the array of times during which the scan was collected
                            scan_setpoints = scan_info['set_temps'] # These are the set temperatures for the scan
                            
                            avg_setpoint = np.around(np.average(scan_setpoints),1 )
                            
                            if not plot_scan_ranges_on_setpoints:
                                y_arr = np.zeros_like(scan_times)
                            else:
                                y_arr = scan_setpoints
                            
                            # Get useful average values:  {{{
                            avg_entries = scan_log_info['avg_logvals']
                            std_entries = scan_log_info['stdev_logvals']

                            scan_time_s = entry['scantime'] # The actual calculated scan time in seconds
                            scan_time_min = scan_time_s/60 # Actual scantime in min
                            
    
                            avg_tca = avg_entries['avg_TC_As']
                            std_tca = std_entries['std_TC_As']
    
                            avg_tcb = avg_entries['avg_TC_Bs']
                            std_tcb = std_entries['std_TC_Bs']
    
                            avg_deltat = avg_entries['avg_delta_Ts']
                            std_deltat = std_entries['std_delta_Ts']
    
                            avg_deltat_TC = avg_entries['avg_delta_TCs']
                            std_deltat_TC = std_entries['std_delta_TCs']
                            #}}}
                            hovertemplate = 'Time (min): %{x}<br>' + f'Scan key: {key}<br>Scan name: {scan_file}, {user_name}<br>Setpoint: {avg_setpoint} {self._degree} C<br>Avg TCA: {avg_tca:.3f} ± {std_tca:.3f} {self._degree}C<br>Avg TCB: {avg_tcb:.3f} ± {std_tcb:.3f} {self._degree}C <br>Avg ∆T (between TCs): {avg_deltat_TC:.3f} ± {std_deltat_TC:.3f} {self._degree} C'
                            color = self._get_random_color()
                            self.add_data_to_plot(
                                scan_times, 
                                y_arr, 
                                name = user_name,
                                show_in_legend = False, 
                                color = color,
                                hovertemplate = hovertemplate, 
                                *args, **kwargs
                            )
                        
            #}}}
            self.show_figure()
        #}}} 

    #}}}
    # plot_scan_histogram: {{{
    def plot_scan_histogram(self, 
            scan_idx:int = 0,
            nbins:int = 5,
            tc_a_label:str = 'Thermocouple A',
            tc_b_label:str = 'Thermocouple B',
            color_tc_a = None,
            color_tc_b = None,
            *args,
            **kwargs,
            ):
        '''
        allows you to plot a histogram for the 
        temperatures of a particular scan
        ''' 
        scan_info = self.experiment_dict[scan_idx]['log_info']['scan_info']

        tc_a = scan_info['TC_As']
        tc_b = scan_info['TC_Bs']
        
        xaxis_title = f'Temperature ({self._degree} C)'
        
        # A Thermocouple
        self.plot_histogram(tc_a, nbins, color = color_tc_a, title_text = tc_a_label,  xaxis_title = xaxis_title, show_figure = True, *args, **kwargs)
        # B Thermocouple: 
        self.plot_histogram(tc_b, nbins, color = color_tc_b, title_text = tc_b_label,  xaxis_title = xaxis_title, show_figure = True, *args, **kwargs)
        
    #}}}
#}}}
