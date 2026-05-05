# Authorship: {{{
''' 
Written by: Dario C. Lewczyk
Date: 01/20/2026
'''
#}}}
# Imports: {{{
from aps_11bm_tools.utils.utils import Utils
from aps_11bm_tools.exporter.io import ExperimentExporter
import os
#}}}
# ExperimentParser: {{{
class ExperimentParser(Utils, ExperimentExporter):
    # INIT: {{{ 
    def __init__(self, 
            fileextension:str = 'xye',
            data_dir:str = None, 
            output_dir:str = None,
            log_dir:str = None, 
            log_extension:str = 'txt',
            log_separator:str = '\t',
            convert_xye_files:bool = False,
            ):
        self.home_dir = os.getcwd()
        self.data_dir = data_dir
        self.output_dir = output_dir 
        ExperimentExporter.__init__(self) #self.experiment_dict from this
        

        self.log_dir = log_dir
        self.log_extension = log_extension
        self.log_separator = log_separator
         
        self.log_files = None
        self.log = {} 

        # If given a data directory: {{{ 
        if self.data_dir:
            self.experiment_dict = self.parse_and_convert_patterns(
                    experiment_dict=self.experiment_dict,
                    fileextension=fileextension,
                    data_dir = self.data_dir, 
                    output_dir= self.output_dir, 
                    convert_xye_files = convert_xye_files) 
        #}}}
        # Parse the logs (If not passing a log directory, does nothing): {{{
        if self.log_dir and self.log_extension:
            self.parse_logs(
                    log_dir = self.log_dir, 
                    log_extension = self.log_extension, 
                    log_separator= self.log_separator
            )
        #}}}
        # complete the experiment dictionary: {{{
        if self.experiment_dict != {} and self.log != {}:
            self.experiment_dict = self.complete_experiment_dict(
                experiment_dict=self.experiment_dict,
                log = self.log,
            )
        #}}} 
        os.chdir(self.home_dir)
    #}}}
#}}}
