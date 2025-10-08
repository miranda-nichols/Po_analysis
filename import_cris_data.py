import numpy as np
import pandas as pd
import os
import matplotlib.pyplot as plt
from scipy.constants import speed_of_light

def import_cris_dataset(data_folder, mass, scan, ref_channel=None, note='',
                        voltage_scanning=False,
                        convert_to_rest_frame=True,
                        apply_wavenumber_correction=False,
                        reference=None,
                        diode_wavenumber=12816.470353,
                        hene_wavenumber=15798,
                        verbose=False):
    '''
    ref_channel: channel in WS-U for referencing (diode or HeNe)
    data_folder: the folder that contains the mass folders with the cris data
    mass: mass number of the isotope
    scan: scan number to be analyzed
    note: add note on the plots
    convert_to_rest_frame: convert the wavenumbers to the rest frame
    apply_wavenumber_correction: correct for wavelength shifts
    reference: 'diode' or 'hene'
    diode_wavenumber: wavenumber of locked diode laser
    hene_wavenumber: wavenumber of locked hene laser
    '''

    # define path for the scan
    PATH = os.path.join(data_folder, str(mass), f"scan_{scan}") + os.sep

    # ********************
    tagger_path = PATH + "tagger_ds.csv"
    wavemeter_path = PATH + "wavemeter_ds.csv"
    wavemeter_pdl_path = PATH + "wavemeter_pdl_ds.csv"
    iscool_path = PATH + "iscool_ds.csv"
    iscool2_path = PATH + "iscool2_ds.csv"
    diodes_path = PATH + "diodes_ds.csv"
    cec_voltage_path = PATH + "cec_voltage_ds.csv"
    opo_qmini_path = PATH + "opo_qmini_ds.csv"
    opo_waveye_path = PATH + "opo_waveye_ds.csv"
    powermeter_1_path = PATH + "powermeter_1_ds.csv"

    tagger_columns = ['timestamp', 'offset', 'bunch_no', 'events_per_bunch', 'channel', 'delta_t']
    wavemeter_pdl_columns = ['timestamp', 'offset', 'wavenumber_pdl_1']
    iscool_columns = ['timestamp', 'offset', 'iscool_voltage']
    iscool2_columns = ['timestamp', 'offset', 'iscool2_voltage']
    diodes_columns = ['timestamp', 'offset', 'photodiode_1', 'photodiode_2', 'photodiode_3', 'photodiode_4']
    cec_voltage_columns = ['timestamp', 'offset', 'cec_measured_voltage', 'cec_set_voltage']
    opo_qmini_columns = ['timestamp', 'offset', 'wavenumber_opo', 'wavenumber_Qmini']
    opo_waveye_columns = ['timestamp', 'offset', 'wavenumber_opo', 'wavenumber_WaveEye']
    powermeter_1_columns = ['timestamp', 'offset', 'powermeter_1']

    no_tagger, no_opo_qmini, no_opo_waveye, no_iscool2, no_powermeter_1  = False, False, False, False, False
    no_wavemeter, no_wavemeter_pdl, no_iscool, no_diodes, no_cec_voltage = True, True, True, True, True

    try:
        tagger = pd.read_csv(tagger_path, sep=';', header=None, names=tagger_columns)
        # tagger.drop(labels=['offset', 'bunch_no'], axis=1, inplace=True)  # I CHANGED THIS
        tagger.drop(labels=['offset'], axis=1, inplace=True)
        if verbose: print('tagger files detected')
        no_tagger = False
    except:
        no_tagger = True
        if verbose: print('tagger files not detected')

    try: 
        opo_qmini = pd.read_csv(opo_qmini_path, sep=';', header=None, names=opo_qmini_columns)
        opo_qmini.drop(labels=['offset'], axis=1, inplace=True)
        if verbose: print('opo qmini files detected')
        no_opo_qmini = False
    except:
        no_opo_qmini = True
        if verbose: print('opo qmini files not detected')

    try: 
        opo_waveye = pd.read_csv(opo_waveye_path, sep=';', header=None, names=opo_waveye_columns)
        opo_waveye.drop(labels=['offset', 'wavenumber_opo'], axis=1, inplace=True)
        if verbose: print('opo waveye files detected')
        no_opo_waveye = False
    except:
        no_opo_waveye = True
        if verbose: print('opo waveye files not detected')

    try:
        with open(PATH + "metadata_wavemeter_ds.txt", 'r') as file:
            if ('mixed' in file.readlines()):
                wavemeter_columns = ['timestamp', 'offset', 'wavenumber_1', 'wavenumber_2',
                                     'wavenumber_3', 'wavenumber_4', 'wavenumber_mixed']
                if verbose: print('mixed found')
            else:
                wavemeter_columns = ['timestamp', 'offset', 'wavenumber_1', 'wavenumber_2',
                                     'wavenumber_3', 'wavenumber_4']  #, 'wavenumber_mixed']
                if verbose: print('mixed not found')

        wavemeter = pd.read_csv(wavemeter_path, sep=';', header=None, names=wavemeter_columns)
        wavemeter.drop(labels=['offset'], axis=1, inplace=True)
        if verbose: print('WS-U files detected')
        no_wavemeter = False
    except:
        no_wavemeter = True
        if verbose: print('WS-U files not detected')

    try:
        wavemeter_pdl = pd.read_csv(wavemeter_pdl_path, sep=';', header=None, names=wavemeter_pdl_columns)
        wavemeter_pdl.drop(labels=['offset'], axis=1, inplace=True)
        if verbose: print('WS-6 files detected')
        no_wavemeter_pdl = False
    except:
        no_wavemeter_pdl = True
        if verbose: print('WS-6 files not detected')

    # try:
    #     iscool = pd.read_csv(iscool_path, sep=';', header=None, names=iscool_columns)
    #     iscool.drop(labels=['offset'], axis=1, inplace=True)
    #     if verbose: print('iscool files detected')
    #     no_iscool = False
    # except:
    #     no_iscool = True
    #     if verbose: print('iscool files not detected')

    try:
        iscool2 = pd.read_csv(iscool2_path, sep=';', header=None, names=iscool2_columns)
        iscool2.drop(labels=['offset'], axis=1, inplace=True)
        if verbose: print('iscool2 files detected')
        no_iscool2 = False
    except:
        no_iscool2 = True
        if verbose: print('iscool2 files not detected')

    try:
        powermeter_1 = pd.read_csv(powermeter_1_path, sep=';', header=None, names=powermeter_1_columns)
        powermeter_1.drop(labels=['offset'], axis=1, inplace=True)
        if verbose: print('powermeter_1 files detected')
        no_powermeter_1 = False
    except:
        no_powermeter_1 = True
        if verbose: print('powermeter_1 files not detected')

    # try:
    #     diodes = pd.read_csv(diodes_path, sep=';', header=None, names=diodes_columns)
    #     diodes.drop(labels=['offset'], axis=1, inplace=True)
    #     if verbose: print('diodes file detected')
    #     no_diodes = False
    # # except:
    #     no_diodes = True
    #     if verbose: print('diodes files not detected')

    # try:
    #     cec_voltage = pd.read_csv(cec_voltage_path, sep=';', header=None, names=cec_voltage_columns)
    #     cec_voltage.drop(labels=['offset'], axis=1, inplace=True)
    #     if verbose: print('cec_voltage files detected')
    #     no_cec_voltage = False
    # except:
    #     no_cec_voltage = True
    #     if verbose: print('cec_voltage files not detected')
    


    devices_to_concat = []
    if not no_tagger:
        devices_to_concat.append(tagger)
    # if not no_wavemeter:
    #     devices_to_concat.append(wavemeter)
    # if not no_wavemeter_pdl:
    #     devices_to_concat.append(wavemeter_pdl)
    if not no_opo_qmini: 
        devices_to_concat.append(opo_qmini)
    if not no_opo_waveye:
        devices_to_concat.append(opo_waveye)
    # if not no_iscool:
    #     devices_to_concat.append(iscool)
    if not no_iscool2:
        devices_to_concat.append(iscool2)
    if not no_powermeter_1:
        devices_to_concat.append(powermeter_1)
    # if not no_diodes:
    #     devices_to_concat.append(diodes)
    # if not no_cec_voltage:
    #     devices_to_concat.append(cec_voltage)

    data = pd.concat(devices_to_concat)
    # make a copy of the timestamp column before making it our index
    data['timestamp_copy'] = data['timestamp']
    data = data.set_index(['timestamp'])
    data = data.sort_index()

    # ##########################
    # fill blank values in independent parameters and drop lines with blank values in counts
    # for name in ['wavenumber_pdl_1', 'wavenumber_1', 'wavenumber_2', 'wavenumber_3', 'wavenumber_4', 'wavenumber_mixed',
    #              'iscool_voltage', 'iscool2_voltage', 'photodiode_1', 'photodiode_2', 'photodiode_3',
    #              'photodiode_4', 'cec_measured_voltage', 'cec_set_voltage']:
    #     try:
    #         data[name] = data[name].fillna(method='ffill')
    #         data[name] = data[name].fillna(method='bfill')
    #     except Exception as e:
    #         if verbose: print(e, 'couldnt front or back fill')
    #         pass

    # data = data.dropna()
    # Drop blank and constant columns
    data = data.dropna(axis=1, how='all')
    data = data.loc[:, (data != data.iloc[0]).any()]

    # Fill forward/back for whatever remains
    for col in data.columns:
        data[col] = data[col].ffill().bfill()


    # to calibrate iscool, multiply by 5963.39. This scale comes from the voltage divider
    if not no_iscool:
        data['iscool_voltage'] = data['iscool_voltage'] * 5963.39  # ORIGINAL ONE FROM MICHALIS
    if not no_iscool2:
        data['iscool2_voltage'] = data['iscool2_voltage'] * 10000  # ORIGINAL ONE FROM MICHALIS

    # combine the voltages
    try:
        if voltage_scanning:
            if verbose: print('voltage scanning selected')
            data['voltage'] = data['iscool2_voltage'] - data['cec_measured_voltage'] * 1000
            # this has to be minus, right? yes, also you can add a calibration factor, for silver this was * 1.005030
        else:
            data['voltage'] = data['iscool2_voltage']
    except:
        try:
            data['voltage'] = data['iscool_voltage']
        except:
            if verbose: print('NO ISCOOL VOLTAGE DETECTED')
            raise ValueError

    if not no_tagger:
        data['delta_t'] = data['delta_t'] / 2000  # normalize the tof. The tagger has channels of 500 ps each. Convert to 1 us

    if apply_wavenumber_correction:
        if verbose: print('Wavenumber correction: APPLIED')
        if reference == 'diode':
            if verbose: print('Diode correction chosen')
            data['correction'] = data[ref_channel] - diode_wavenumber
        elif reference == 'hene':
            if verbose: print('He:Ne correction chosen')
            data['correction'] = data[ref_channel] - hene_wavenumber
        else:
            data['correction'] = 0
            if verbose: print('you did not choose a valid reference option')

        for name in ['wavenumber_1', 'wavenumber_2', 'wavenumber_3', 'wavenumber_4']:
            data[name] = data[name] - data['correction']

    return data

def clean_cris_dataset(data, centroid=None, ref_channel=None,
                       convert_to_rest_frame=True, voltage_scanning=False):
    """
    data: DataFrame produced by import_cris_dataset()
    convert_to_rest_frame: (placeholder flag; not applied here)
    centroid: expected centroid of the structure (not used here)
    ref_channel: reference channel name (not used here)
    """

    # create observed_* copies of available wavenumber columns
    # for name in ['wavenumber_pdl_1', 'wavenumber_1', 'wavenumber_2',
    #              'wavenumber_3', 'wavenumber_4']:
    for name in ['wavenumber_opo']: # let's say that this is the observed currently (will change for other scans not OPO)
        try:
            data['observed_' + name] = data[name]
        except Exception as e:
            # column missing in this dataset — skip
            # print(e)
            pass

    return data

def bin_cris_dataset(data, scan, mass, precise_mass, binsize=50,
                     spectrum_to_bin='opo', frequency_multiplier=1,
                     pdl=False, wavenumber_limit=11600,
                     tof_lower=0, tof_upper=1000, tof_binsize=0.1,
                     apply_tof_gate=False, plot_tof=False,
                     export_tof=False, voltage_scanning=False,
                     binsize_voltage=1,
                     mass_data=None, transition_wavenumber=0):
    '''
    data: dataframe to bin
    binsize: binsize in MHz
    spectrum_to_bin: defines wavemeter channel to bin
    pdl: if True, binned spectrum is pdl_1
    wavenumber_limit: lower wavenumber that the bins can start from
    tof_lower: lower limit of flight time (μs) for ToF spectrum
    tof_upper: upper limit of flight time (μs)
    tof_binsize: binsize in μs for the ToF spectrum
    '''
    binsize_cm = binsize * 0.0000334  # convert MHz to cm⁻¹

    # which spectroscopy channel to use
    if pdl:
        channel = 'pdl_1'
    else:
        channel = str(spectrum_to_bin)

    # apply time-of-flight gate if requested
    if apply_tof_gate:
        data = data[(data['delta_t'] < 0) |
                    ((data['delta_t'] >= tof_lower) &
                     (data['delta_t'] < tof_upper))]

    # convert to numpy arrays
    timestamp = data['timestamp_copy'].to_numpy()
    counts = data['events_per_bunch'].to_numpy()
    delta_t = data['delta_t'].to_numpy()

    # -------------------------
    #   SELECT SPECTROSCOPY CHANNEL
    # -------------------------
    data = data.loc[
        (data['observed_wavenumber_' + str(channel)] >= wavenumber_limit) &
        (data['observed_wavenumber_' + str(channel)] <= 40500)
    ]

    wavenumber = data['observed_wavenumber_' + str(channel)].to_numpy() * frequency_multiplier
    spectrum_lower = wavenumber.min()
    spectrum_upper = wavenumber.max()
    spectrum_bins = np.arange(spectrum_lower, spectrum_upper + binsize_cm, binsize_cm)
    
    # -------------------------
    #   TOF SPECTRUM
    # -------------------------
    tof_bins = np.arange(tof_lower, tof_upper + tof_binsize, tof_binsize)
    tof, tof_edges = np.histogram(a=delta_t, bins=tof_bins)
    tof_centers = tof_edges[:-1] + np.diff(tof_edges) / 2

    if plot_tof:
        plt.figure(figsize=(8, 4))
        plt.plot(tof_centers, tof, drawstyle='steps')
        plt.xlabel(r'Time of flight ($\mu$s)')
        plt.ylabel('Total counts')
        plt.title(f'Selected ToF region: {tof_lower}-{tof_upper} μs  '
                  f'bin={tof_binsize} μs, apply_tof_gate={apply_tof_gate}')
        plt.grid(True)
        plt.tight_layout()
        plt.show()

    if export_tof:
        df_tof = pd.DataFrame({'tof_x': tof_centers, 'tof_y': tof})
        fn = f"tofspec_scan{scan}_mass{mass}_binsize{tof_binsize*1000:.1f}ns.csv"
        df_tof.to_csv(fn, index=False)
        print(f"Exported ToF CSV: {fn}")

    # -------------------------
    #   VOLTAGE SCANNING / NON-VOLTAGE SCANNING MODES
    # -------------------------
    if not voltage_scanning:
        voltage = data['voltage'].to_numpy()
        beta = np.sqrt(1 - ((precise_mass * 931.49410242 * 1e6) ** 2) /
                       ((voltage + (precise_mass * 931.49410242 * 1e6)) *
                        (voltage + (precise_mass * 931.49410242 * 1e6))))
        data['observed_wavenumber_' + str(channel)] = (
            wavenumber * (1 - beta) / np.sqrt(1 - (beta + beta))
        )

        spectrum_bins = np.arange(np.min(data['observed_wavenumber_' + str(channel)]),
                                  np.max(data['observed_wavenumber_' + str(channel)]) + binsize_cm,
                                  binsize_cm)
        data['digit_index'] = np.digitize(data['observed_wavenumber_' + str(channel)],
                                          spectrum_bins)

        groups = data.groupby('digit_index')
        df = pd.DataFrame()
        df[['x', 'xerr']] = groups['observed_wavenumber_' + str(channel)].agg(['mean', 'std'])
        df['y'] = (groups.count()['bunch_no'] -
                   groups['delta_t'].agg(lambda x: x.le(0).sum()))
        df['yerr'] = np.sqrt(df['y'])
        df['bunches'] = [len(arr) for arr in groups['bunch_no'].unique()]
        df['yav'] = df['y'] / df['bunches']
        df['yerrav'] = df['yerr'] / df['bunches']
        df = df.sort_values(by=['x'])
        df.loc[df['yerr'] == 0, 'yerr'] = 1 / np.sqrt(df['bunches'])
        y = df['yav'].to_numpy()
        x = df['x'].to_numpy()
        xerr = df['xerr'].to_numpy()
        yerr = df['yerrav'].to_numpy()
        spectrum = np.array([y, yerr])
        spectrum_centers = np.array([x, xerr])
        spectrum_edges = spectrum_centers
        return tof_centers, tof_edges, tof, spectrum_centers, spectrum_edges, spectrum

    else:
        # voltage scanning mode
        voltage = data['voltage'].to_numpy()
        voltage_bins = np.arange(voltage.min() - binsize_voltage / 2,
                                 voltage.max() + binsize_voltage / 2,
                                 binsize_voltage)
        data['digit_index'] = np.digitize(voltage, voltage_bins)
        beta = np.sqrt(1 - ((precise_mass * 931.49410242 * 1e6) ** 2) /
                       ((voltage + (precise_mass * 931.49410242 * 1e6)) *
                        (voltage + (precise_mass * 931.49410242 * 1e6))))
        data['observed_wavenumber_' + str(channel)] = (
            wavenumber * (1 - beta) / np.sqrt(1 - (beta + beta))
        )
        groups = data.groupby('digit_index')
        df = pd.DataFrame()
        df[['x', 'xerr']] = groups['observed_wavenumber_' + str(channel)].agg([np.mean, np.std])
        df['x'] = (df['x'] - transition_wavenumber) * 29979.2458
        df['y'] = (groups.count()['bunch_no'] -
                   groups['delta_t'].agg(lambda x: x.le(0).sum()))
        df['yerr'] = np.sqrt(df['y'])
        df['bunches'] = [len(arr) for arr in groups['bunch_no'].unique()]
        df['yerrav'] = df['yerr'] / df['bunches']
        df = df.sort_values(by=['x'])
        df.loc[df['yerr'] == 0, 'yerr'] = 1 / np.sqrt(df['bunches'])
        return tof_centers, tof_edges, tof, df

