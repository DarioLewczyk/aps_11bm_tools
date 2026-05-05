# Authorship: {{{
"""
Written by: Dario C. Lewczyk
Date: 01/28/26
"""
#}}}
# imports: {{{ 
import pandas as pd
import numpy as np
#}}}
# Experiment Exporter: {{{
class ExperimentExporter:
    # __init__: {{{ 
    def __init__(self, experiment_dict:dict = {}):
        self.experiment_dict = experiment_dict
    #}}}
    # _flatten_entry: {{{ 
    def _flatten_entry(self, entry):
        flat = {}

        # Basic fields
        flat["filename"] = entry.get("filename")
        flat["scantime"] = entry.get("scantime")
        flat["theoretical_scan_time"] = entry.get("theoretical_scan_time")

        # Header info
        header = entry.get("header_info", {})
        for k, v in header.items():
            flat[f"header_{k}"] = v

        # Log info
        log_info = entry.get("log_info", {})
        flat["log_idx"] = log_info.get("log_idx")
        flat["logfile"] = log_info.get("logfile")

        # Averages
        for k, v in log_info.get("avg_logvals", {}).items():
            flat[k] = v

        # Standard deviations
        for k, v in log_info.get("stdev_logvals", {}).items():
            flat[k] = v

        # Summaries of arrays
        xs = entry.get("tth")
        ys = entry.get("yobs")
        es = entry.get("yerr")

        if isinstance(xs, np.ndarray):
            flat["tth_min"] = xs.min()
            flat["tth_max"] = xs.max()
            flat["tth_points"] = len(xs)

        if isinstance(ys, np.ndarray):
            flat["yobs_mean"] = ys.mean()
            flat["yobs_max"] = ys.max()

        if isinstance(es, np.ndarray):
            flat["yerr_mean"] = es.mean()

        return flat
    #}}}
    # to_dataframe: {{{ 
    def to_dataframe(self):
        rows = []
        for i, entry in self.experiment_dict.items():
            flat = self._flatten_entry(entry)
            flat["index"] = i
            rows.append(flat)
        return pd.DataFrame(rows)
    #}}}
    # to_csv: {{{ 
    def to_csv(self, filename):
        df = self.to_dataframe()
        df.to_csv(filename, index=False)
    #}}}
    # to_excel: {{{ 
    def to_excel(self, filename):
        df = self.to_dataframe()
        df.to_excel(filename, index=False)
    #}}}
    
#}}}
