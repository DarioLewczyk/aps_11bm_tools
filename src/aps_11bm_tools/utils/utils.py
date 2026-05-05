# Authorship: {{{
'''
Dario C. Lewczyk
12/17/25
'''
#}}}
# imports: {{{
import os
import pandas as pd
import numpy as np
from glob import glob
from datetime import datetime, timedelta
import bisect # This speeds up finding timestamps in the logs
import re
if __name__ == "__main__":
    from tqdm import tqdm
else:
    from tqdm.notebook import tqdm
#}}}
# Utils: {{{
class Utils:
    # _parse_temp_timestamp: {{{ 
    def _parse_temp_timestamp(self, ts:str):
        """  Parse timestamps from temp logs """
        fmt = "%Y-%m-%d %H:%M:%S" 
        return datetime.strptime(ts, fmt)
    #}}}
    #  _parse_scanfile_timestamp: {{{ 
    def _parse_scanfile_timestamp(self, ts:str):
        """ Parse timestamps from scan file headers """
        fmt = "%b %d, %Y %H:%M:%S.%f" # Timestamp format in the scan file
        return datetime.strptime(ts, fmt)
    #}}}
    # parse_11bm_data:{{{ 
    def parse_11bm_data(self, 
            filename:str = None,
            fileextension:str = 'xye', 
            **kwargs
        ):
        ''' 
        filename: your data file name
        fileextension: the file extension of your data

        xs: generally, 2theta degrees
        ys: intensity
        es: errors

        returns: xs, ys, es

        kwargs: skiprows: 1
        kwargs: delimiter: ','
        ''' 
        # set defaults: {{{
        skiprows = kwargs.get('skiprows', 0)
        delimiter = kwargs.get('delimiter','\t' )
        debug = kwargs.get('debug', False)

        xs = None
        ys = None
        es = None
        #}}}
        headerlines, header = self._get_header(filename) # If there is a problem with the data file, sometimes this will break
        if debug:
            print(f'Headerlines: {headerlines}')
            print(header)
        # Load the file: {{{
        try:
            loaded_data = np.loadtxt(filename,skiprows = headerlines) # Loaded data
        except:
            headerlines += skiprows
            loaded_data = np.loadtxt(
                    filename,
                    skiprows = headerlines, 
                    delimiter = delimiter,
                    ) # If delimiter needed
        #}}}
        # organizing data:{{{ 
        if fileextension == 'xye':
            xs = loaded_data[:,0]
            ys = loaded_data[:,1]
            es = loaded_data[:,2]
        elif fileextension == 'xy':
            xs = loaded_data[:,0]
            ys = loaded_data[:,1]
            es = None # There are no errors in xy data
           
        #}}}
        return xs, ys, es
            
    #}}}
    # parse_and_convert_xye: {{{
    def parse_and_convert_patterns(self,
            experiment_dict:dict = {},
            fileextension:str = 'xye',
            data_dir:str = None, 
            output_dir:str = None, 
            convert_xye_files:bool = False  
        ):
        ''' 
        fileextension:
            This gives the option to look for other extension types

        This function will parse all the XYE files and save information to the dictionary: 
            self.experiment_dict

        The function also gives you the option to convert the XYE file into an XY file and save into a separate directory within 
        the directory for all of the XYE files (or a custom-defined dictionary)
        '''
        # Data Dir: {{{
        os.chdir(data_dir)
        
        data_files  = glob(f'*.{fileextension}')
        data_files.sort()
        #self.xye_files.sort() # This should sort things  
        #}}}
        # Output Dir (ONLY RELEVANT IF CONVERTING XYE FILES): {{{
        if convert_xye_files:
            if output_dir: 
                if not os.path.exists(output_dir):
                    os.makedirs(output_dir)
            else: 
                output_dir = os.path.join(data_dir, 'xy') 
                if not os.path.exists(output_dir):
                    os.makedirs(output_dir)
        #}}}
        # Loop through XYE Files: {{{
        pbar = tqdm(data_files, desc = 'Loading your files')
        for i, fn in enumerate(pbar):    
            os.chdir(data_dir) # always make sure in data dir
            # default vals:{{{
            xs =0
            ys =0
            es =0
            headerdict = {}
            actual_scan_time =0
            theoretical_scan_time=0
            #}}} 
            # Analyze the data: {{{
            try:
                xs, ys, es = self.parse_11bm_data(filename=fn, fileextension=fileextension)
                # Get information from the header: {{{
                headerlines, header = self._get_header(fn) # Get the header info
                headerdict = self.parse_xye_header(header) 
                actual_scan_time, theoretical_scan_time = self.calculate_scan_length(headerdict) # Values in seconds
                user_fn= headerdict.get('filename') # This is the user-defined filename 
                #}}}
            except:
                print(f'{fn} failed to collect data...')
            #}}} 
            # Update the experiment_dict: {{{
            experiment_dict[i] = {
                'filename': fn, 
                'tth': xs,
                'yobs': ys,
                'yerr': es,
                'header_info': headerdict,
                'scantime': actual_scan_time,
                'theoretical_scan_time': theoretical_scan_time,
            }
            #}}}

            basename = fn.strip(f'.{fileextension}')
            user_fn= user_fn.replace('.','p')
    
            # Make the XY Files: {{{ 
            if convert_xye_files:
                if 'C:' not in filename: 
                    # This check is here because there was a problem with
                    # some data and the filenames printed for those data
                    # had C: in them. Normally, this is not the case.
                    final_name = os.path.join(output_dir,f'{basename}_{user_fn}.xy')     
                else:
                    final_name = os.path.join(output_dir, fn.replace('xye','xy'))
                
                try:
                    with open(final_name, 'w') as f: 
                        for ln in header:
                            f.write(ln)  
                        for j, x in enumerate(xs): 
                            f.write(f'{x}\t{ys[j]}')
                            if j < (len(xs) - 1):
                                f.write('\n')
                        f.close()
                except:
                    print(f'Failed to convert: {fn} to xy')
            #}}}
        #}}}
        return experiment_dict
    #}}}
    # calculate_scan_length: {{{
    def calculate_scan_length(self, headerdict:dict = None):
        '''
        Calculates the length of a scan using information from the header in 2 ways

        using number of steps and time / step

        As well as the theoretical scan time using the difference between the start and end tth values and the step size and time per step

        returns: 1): actual scan time, 2): theoretical scan time
        ''' 
        start_tth = headerdict.get('start_tth')
        end_tth = headerdict.get('finish_tth')
        tth_step = headerdict.get('tth_step')
        num_steps = headerdict.get('num_steps')
        tps = headerdict.get('time_per_step')

        try:
            actual_time = num_steps * tps
            theoretical_time = (end_tth - start_tth)/tth_step * tps
        except:
            actual_time = None
            theoretical_time = None

        return actual_time, theoretical_time
    #}}}
    # _get_header: {{{
    def _get_header(self,xye_file:str = None, printheader:bool = False):
        '''
        This gets the comment lines at the beginning of the XYE file

        '''
        headerlines = 0 # This is the count of lines for the header.
        filename = '' # This is the filename that you as the user choose
        header = []
        with open(xye_file) as f:
            lines = f.readlines()
            # Loop through the lines: {{{
            for line in lines:
                if '/*' in line:
                    record = True
                    header.append(line)
                    headerlines+=1
                elif '#*/' in line:
                    record = False 
                    header.append(line)
                    break
                else:
                    if record:
                        header.append(line)
                        headerlines += 1 # This adds another line 
                if printheader:
                    if record:
                        print(line)
            #}}}
        return headerlines, header
    #}}}
    # parse_xye_header: {{{
    def parse_xye_header(self, header):
        ''' 
        This function parses the xye header lines and gets 
        the relevant and useful information from them. 

        This will also calculate the actual time of the scan
            (uses the number of steps and time / step)
        This calculates the theoretical scan time as well. 

        Values are returned in seconds.
        '''
        header_info = {}
        
        run_number = None
        num_steps = None
        timestamp = None
        filename = None
        start_tth = None
        finish_tth = None
        tth_step = None
        tps = None
        wavelength = None
        # Trial cases to get values: {{{
        for hl in header:
            if 'Run no.' in hl:
                run_number = self._get_header_value(hl)
            elif 'No. steps' in hl:
                num_steps = self._get_header_value(hl)
            elif 'Scan time' in hl:
                timestamp = self._get_header_value(hl)
                timestamp = self._parse_scanfile_timestamp(timestamp) 
            elif 'User' in hl:
                filename = self._get_header_value(hl)
            elif 'Start 2theta' in hl:
                start_tth = self._get_header_value(hl)
            elif 'End 2theta' in hl:
                finish_tth = self._get_header_value(hl)
            elif '2theta step' in hl:
                tth_step = self._get_header_value(hl)
            elif 'Time per step' in hl:
                tps = self._get_header_value(hl)
            elif 'wavelength' in hl:
                wavelength = self._get_header_value(hl)   
        #}}}
        header_info.update({
            'filename': filename,
            'run_number': run_number,
            'timestamp': timestamp,
            'start_tth': start_tth,
            'finish_tth': finish_tth,
            'tth_step': tth_step,
            'num_steps': num_steps,
            'time_per_step': tps,
            'wavelength': wavelength,

        })
        return header_info
       

    #}}}
    # _get_header_value{{{
    def _get_header_value(self,line:str = None ):
        ''' 
        This takes a line from the header of an xy or xye file
        from 11BM and will split the line and return the value with the type you specify 
        '''
        splitline = line.split('=')

        value = splitline[-1]
        value = value.strip('\n')
        value = value.strip(' ')
        try:
            value = int(value)
        except ValueError: 
            try:
                value = float(value)
            except ValueError:
                pass 
        return value
    #}}}
    # _discover_logfiles: {{{ 
    def _discover_logfiles(self, log_dir: str, log_extension: str):
        os.chdir(log_dir)
        files = glob(f"*.{log_extension}")
        return sorted(files)

    #}}}
    # _parse_single_logfile: {{{ 
    def _parse_single_logfile(self, logfile:str, log_separator:str):
        """ 
        Parse a single temperature logfile into a structured dictionary
        Returns None if the file is malformed
        """

        try:
            df = pd.read_csv(
                logfile,
                sep=log_separator,
                index_col=False,
                on_bad_lines="skip"
            )
            keys = list(df.keys())
        except:
            return None
    
        # Expect exactly 13 columns
        if len(keys) != 13:
            return None
    
        # Extract arrays
        set_temp     = np.array(df[keys[0]])
        ramp_temp    = np.array(df[keys[1]])
        actual_temp  = np.array(df[keys[2]])
        monitor_temp = np.array(df[keys[3]])
        delta_T      = np.array(df[keys[4]])
        delta_TC     = np.array(df[keys[5]])
        tcv          = np.array(df[keys[6]])
        P            = np.array(df[keys[7]])
        I            = np.array(df[keys[8]])
        D            = np.array(df[keys[9]]) 

        timestamps = df[keys[10]]
        datetime_lst = sorted(
            [self._parse_temp_timestamp(ts) for ts in timestamps]
        )
    
        unix_times = np.array(df[keys[12]])
        times_min = (unix_times - unix_times[0]) / 60
    
        return {
            "filename": logfile,
            "log_info": {
                "times_min": times_min,
                "set_temps": set_temp,
                "ramp_temps": ramp_temp,
                "TC_As": actual_temp,
                "TC_Bs": monitor_temp,
                "delta_Ts": delta_T,
                "delta_TCs": delta_TC,
                "TCVs": tcv,
                "Ps": P,
                "Is": I,
                "Ds": D,
                "UNIX_times": unix_times,
                "timestamps": datetime_lst,
            },
        }
    #}}}
    #  parse_one_log: {{{ 
    def parse_one_log(self, logfile: str, log_separator: str = "\t"):
        return self._parse_single_logfile(logfile, log_separator)

    #}}}
    # parse_logs: {{{ 
    def parse_logs(self, log_dir=None, log_extension="txt", log_separator="\t"):
        """
        Discover log files and parse them into self.log.
        """
        self.log = {}
        self.log_dir = log_dir
        self.log_extension = log_extension
    
        try:
            logfiles = self._discover_logfiles(log_dir, log_extension)
        except Exception:
            raise ValueError(f"{log_dir} is not a valid log directory")
    
        logs_recorded = 0
    
        for logfile in logfiles:
            parsed = self._parse_single_logfile(logfile, log_separator)
    
            if parsed is not None:
                self.log[logs_recorded] = parsed
                logs_recorded += 1
    
    #}}}
    # complete_experiment_dict: {{{
    def complete_experiment_dict(self,
            experiment_dict:dict = None,
            log:dict = None,
        ):
        '''
        This function will loop through "self.experiment_dict" and "self.log"
        It will enable us to match log info with scan files in the 
        experiment_dict

        Creates the entry: "log_info": 
            log_idx: This entry tells the index of the logfile from the 
                    log dictionary
            scan_info: This entry contains all relevant information for the 
                        particular scan you are looking at
            
        '''
        run = True
        # Check if the function can run: {{{
        if experiment_dict == {}:
            print('You need an experiment dict before running "complete_experiment_dict"')
            run = False
        if log == {}:
            print('You need a log dictionary before running "complete_experiment_dict"')
            run = False
        #}}}
        # Run the function: {{{
        if run:
            pbar1 = tqdm(experiment_dict.items(),
                    desc = 'Completing experiment_dict...',
                    position= 0,
                    leave = True 
            )
            for i, xye_entry in pbar1: 
                pbar1.set_description_str(f'Updating EXP Dict {i}:')
                xye_entry.update({'log_info': {}})
                try:
                    header_info = xye_entry['header_info']
                    # This is the timestamp for the xye file
                    xye_timestamp = header_info['timestamp'] 
                    num_steps = header_info['num_steps']
                    tps = header_info['time_per_step']
                    scantime_s = num_steps * tps # This is the scan time in seconds


                    for j, log_entry in log.items():
                        # list of timestamps covered by the log
                        log_timestamps = log_entry['log_info']['timestamps'] 
                        start_idx, end_idx = self.find_scan_indices(
                                dt_list= log_timestamps, 
                                target_dt=xye_timestamp, 
                                scantime=scantime_s
                        )
                        if start_idx != None and end_idx != None:
                            filename = header_info['filename']
                            logfile = log_entry['filename']
                            #print(f'The file: {filename} corresponds to logfile {j}: {logfile}')
                            #print(f'\tTimestamp (scanfile): {xye_timestamp}\n\tTimestamp (log: {log_timestamps[start_idx]})')
                            
                            log_info = log_entry['log_info']
                            #print(log_info.keys())
                            experiment_dict[i]['log_info'] = {
                                    'log_idx': j,
                                    'logfile':logfile,
                                    'avg_logvals': {},
                                    'stdev_logvals': {},
                                    'scan_info': {
                                        'start_idx': start_idx,
                                        'end_idx': end_idx,

                                    }, 
                            }
                            for key, value in log_info.items():
                                
                                experiment_dict[i]['log_info']['scan_info'].update({
                                    key:value[start_idx:end_idx], 
                                })
                                try:
                                    value_slice = np.array(value[start_idx:end_idx]) # This should be the slice of the value for the scan
                                    avg_value = np.average(value_slice) 
                                    std_value = np.std(value_slice)
                                    experiment_dict[i]['log_info']['avg_logvals'].update({
                                        f'avg_{key}': avg_value,
                                    })
                                    experiment_dict[i]['log_info']['stdev_logvals'].update({
                                        f'std_{key}': std_value,
                                    })
                                except:
                                    pass

                            
                except:
                    basename = xye_entry['filename']
                    print(f'Problem with entry: {i}: {basename}')

                    
        #}}}
        return experiment_dict
    #}}}
    # find_scan_indices: {{{
    def find_scan_indices(self, dt_list:list = None, target_dt = None, scantime:float = None):
        ''' 
        NOTE: 
            dt_list MUST be sorted ascending!!

        dt_list: This is a list of timestamps using datetime objects (from the logfile)
        target_dt: This is the datetime object of the timestamp for the XYE file
        scantime: This is the time that the scan took to complete in seconds

        RETURNS: 
            IDX closest to the scanfile
            IDX closest to the time the scan finished
        '''
        floats = [ts.timestamp() for ts in dt_list] # This gives a list of the float times
        target_f = target_dt.timestamp() # Target time in float form

        if target_f < floats[0] or target_f > floats[-1]:
            return None, None

        # Find the index of the closest match
        idx_closest = self.find_closest_index(floats, target_f)
        closest_val_f = floats[idx_closest]

        # Calculate the scan end target and check the range
        scan_end_target_f = target_f + scantime # Get the target time + scan time
        if scan_end_target_f > floats[-1] or scan_end_target_f < floats[0]:
            return None, None
        # Find the index of the time closest to the target + scantime
        idx_scan_end = self.find_closest_index(floats, scan_end_target_f) # This will give us the index
        
        return idx_closest, idx_scan_end


    #}}}
    # find_closest: {{{
    def find_closest_index(self, arr, target):
        ''' 
        Helper function to find the index of a value in a list 
        using bisect.

        NOTE: MUST SORT arr ASCENDING!
        '''
        idx = bisect.bisect_left(arr, target)
        if idx == 0: return 0
        if idx == len(arr): return len(arr-1)

        before = arr[idx -1]
        after  = arr[idx]
        # Return the index of whichever is mathematically closer
        return idx if (after - target) < (target - before) else idx - 1
    #}}} 
    # get_logtime: {{{
    def get_logtime(
            self, 
            current_timestamp:str = None, 
            scantime:float = None, 
            timestamps:list = None, 
            tolerance_seconds:float = 1
    ):
        '''
        current_timestamp: This is the timestamp string for a particular 
                            region in the logfile
        scantime: This is the length of time that your scan took (in seconds)
        timestamps: This is a list of the timestamp strings
        tolerance_seconds: This is the tolerance in seconds allowed 
                            for the current timestamp + scantime
        '''
        base = self._parse_temp_timestamp(current_timestamp) 
        # Get approximate time of the end of the scan
        target = base + timedelta(seconds=scantime) 
        tol = timedelta(seconds = tolerance_seconds)

        parsed = [self._parse_temp_timestamp(ts) for ts in timestamps]
        diffs = [abs(ts-target) for ts in parsed]

        idx = min(range(len(diffs)), key = lambda i: diffs[i])

        if diffs[idx] <= tol:
            return idx, timestamps[idx]
        else:
            return None, None

    #}}}
#}}}
