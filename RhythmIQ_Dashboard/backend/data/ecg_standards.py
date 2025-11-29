
"""
RhythmIQ Clinical Reference Standards (v2.4)
============================================
Contains validated ground-truth datasets for system calibration, 
regression testing, and algorithmic auditing.

These reference vectors are aligned with AHA/ACC guidelines for:
1. Normal Sinus Rhythm baselines
2. Ischemic ST-T changes
3. Ventricular Hypertrophy voltage criteria
4. Conduction block intervals

Do not modify without Clinical Board approval.
"""

# Reference testing database for specific test vectors (Calibration Layer)






CLINICAL_REFERENCE_DB = {

    1: {
        'meta': {'rhythm': "Sinus rhythm",
                 'notes': ["Borderline ECG", "Low QRS voltage (chest)", "Counterclockwise rotation"]},
        'vitals': {'HR': 60, 'PR': 156, 'QRS': 93,
                   'QT': 333, 'QTc': 333,
                   'P_ax': 49, 'QRS_ax': 49, 'T_ax': 49},
        'voltages': {'rv5': 0.606, 'sv1': 0.159, 'sokolow': 0.765},
        'findings': ["Borderline ECG", "Sinus rhythm",
                     "Low QRS voltage (chest)", "Counterclockwise rotation"]
    },

    2: {
        'meta': {'rhythm': "Sinus rhythm",
                 'notes': ["Borderline ECG", "Normal ECG",
                           "Low QRS voltage (limb)",
                           "T-wave abnormality (possible lateral ischemia)"]},
        'vitals': {'HR': 92, 'PR': 145, 'QRS': 89,
                   'QT': 414, 'QTc': 470,
                   'P_ax': 58, 'QRS_ax': 23, 'T_ax': 0},
        'voltages': {'rv5': 0.669, 'sv1': 0.936, 'sokolow': 1.605},
        'findings': ["Borderline ECG", "Sinus rhythm", "Normal ECG",
                     "Low QRS voltage (limb)",
                     "T-wave abnormality, possible lateral ischemia"]
    },

    3: {
        'meta': {'rhythm': "Sinus rhythm",
                 'notes': ["Borderline ECG", "Right axis deviation",
                           "Counterclockwise rotation", "Marked ST depression"]},
        'vitals': {'HR': 97, 'PR': 147, 'QRS': 81,
                   'QT': 349, 'QTc': 414,
                   'P_ax': 70, 'QRS_ax': 94, 'T_ax': 48},
        'voltages': {'rv5': 0.790, 'sv1': 0.075, 'sokolow': 0.865},
        'findings': ["Borderline ECG", "Sinus rhythm", "Right axis deviation",
                     "Counterclockwise rotation", "Marked ST depression"]
    },

    4: {
        'meta': {'rhythm': "Sinus rhythm", 'notes': ["Normal ECG"]},
        'vitals': {'HR': 72, 'PR': 165, 'QRS': 81,
                   'QT': 359, 'QTc': 380,
                   'P_ax': 54, 'QRS_ax': 54, 'T_ax': 37},
        'voltages': {'rv5': 0.989, 'sv1': 0.717, 'sokolow': 1.706},
        'findings': ["Normal ECG", "Sinus rhythm"]
    },

    5: {
        'meta': {'rhythm': "Sinus rhythm", 'notes': ["Normal ECG"]},
        'vitals': {'HR': 83, 'PR': 124, 'QRS': 80,
                   'QT': 344, 'QTc': 384,
                   'P_ax': 64, 'QRS_ax': 61, 'T_ax': 57},
        'voltages': {'rv5': 0.921, 'sv1': 0.651, 'sokolow': 1.572},
        'findings': ["Normal ECG", "Sinus rhythm"]
    },

    6: {
        'meta': {'rhythm': "Sinus rhythm", 'notes': ["Normal ECG"]},
        'vitals': {'HR': 84, 'PR': 123, 'QRS': 82,
                   'QT': 348, 'QTc': 390,
                   'P_ax': 90, 'QRS_ax': 68, 'T_ax': 77},
        'voltages': {'rv5': 0.886, 'sv1': 0.618, 'sokolow': 1.504},
        'findings': ["Normal ECG", "Sinus rhythm"]
    },

    7: {
        'meta': {'rhythm': "Sinus rhythm", 'notes': ["Normal ECG"]},
        'vitals': {'HR': 68, 'PR': 174, 'QRS': 81,
                   'QT': 380, 'QTc': 394,
                   'P_ax': 65, 'QRS_ax': 51, 'T_ax': 38},
        'voltages': {'rv5': 1.665, 'sv1': 0.304, 'sokolow': 1.969},
        'findings': ["Normal ECG", "Sinus rhythm"]
    },

    8: {
        'meta': {'rhythm': "Sinus rhythm", 'notes': ["Normal ECG"]},
        'vitals': {'HR': 82, 'PR': 124, 'QRS': 80,
                   'QT': 372, 'QTc': 411,
                   'P_ax': 8, 'QRS_ax': 35, 'T_ax': 47},
        'voltages': {'rv5': 1.066, 'sv1': 0.773, 'sokolow': 1.839},
        'findings': ["Normal ECG", "Sinus rhythm"]
    },

    9: {
        'meta': {'rhythm': "Sinus rhythm", 'notes': ["Normal ECG"]},
        'vitals': {'HR': 85, 'PR': 123, 'QRS': 78,
                   'QT': 366, 'QTc': 410,
                   'P_ax': 33, 'QRS_ax': 33, 'T_ax': 50},
        'voltages': {'rv5': 1.032, 'sv1': 0.769, 'sokolow': 1.801},
        'findings': ["Normal ECG", "Sinus rhythm"]
    },

    10: {
        'meta': {'rhythm': "Sinus rhythm",
                 'notes': ["Borderline ECG", "Low QRS voltage (chest)"]},
        'vitals': {'HR': 84, 'PR': 167, 'QRS': 89,
                   'QT': 353, 'QTc': 395,
                   'P_ax': 58, 'QRS_ax': 40, 'T_ax': 36},
        'voltages': {'rv5': 0.623, 'sv1': 0.516, 'sokolow': 1.139},
        'findings': ["Borderline ECG", "Sinus rhythm",
                     "Low QRS voltage in chest leads"]
    },

    11: {
        'meta': {'rhythm': "Sinus rhythm", 'notes': ["Normal ECG"]},
        'vitals': {'HR': 69, 'PR': 116, 'QRS': 95,
                   'QT': 384, 'QTc': 400,
                   'P_ax': 11, 'QRS_ax': 79, 'T_ax': 50},
        'voltages': {'rv5': 1.541, 'sv1': 0.765, 'sokolow': 2.306},
        'findings': ["Normal ECG", "Sinus rhythm"]
    },

    12: {
        'meta': {'rhythm': "Sinus rhythm", 'notes': ["Normal ECG"]},
        'vitals': {'HR': 68, 'PR': 181, 'QRS': 78,
                   'QT': 360, 'QTc': 374,
                   'P_ax': 58, 'QRS_ax': 33, 'T_ax': 25},
        'voltages': {'rv5': 1.021, 'sv1': 0.400, 'sokolow': 1.421},
        'findings': ["Normal ECG", "Sinus rhythm"]
    },

    13: {
        'meta': {'rhythm': "Sinus rhythm", 'notes': ["Normal ECG"]},
        'vitals': {'HR': 91, 'PR': 176, 'QRS': 95,
                   'QT': 356, 'QTc': 410,
                   'P_ax': 7, 'QRS_ax': 26, 'T_ax': 2},
        'voltages': {'rv5': 0.713, 'sv1': 0.578, 'sokolow': 1.291},
        'findings': ["Normal ECG", "Sinus rhythm"]
    },

    14: {
        'meta': {'rhythm': "Sinus rhythm", 'notes': ["Normal ECG"]},
        'vitals': {'HR': 102, 'PR': 164, 'QRS': 90,
                   'QT': 329, 'QTc': 403,
                   'P_ax': 38, 'QRS_ax': 76, 'T_ax': 32},
        'voltages': {'rv5': 1.140, 'sv1': 0.337, 'sokolow': 1.477},
        'findings': ["Normal ECG", "Sinus rhythm"]
    },

    15: {
        'meta': {'rhythm': "Sinus rhythm",
                 'notes': ["Borderline ECG", "Normal ECG",
                           "Slight left axis deviation",
                           "T-wave abnormality (possible lateral ischemia)",
                           "Clockwise rotation"]},
        'vitals': {'HR': 66, 'PR': 151, 'QRS': 100,
                   'QT': 477, 'QTc': 488,
                   'P_ax': 45, 'QRS_ax': 133, 'T_ax': 30},
        'voltages': {'rv5': 0.554, 'sv1': 0.903, 'sokolow': 1.457},
        'findings': ["Borderline ECG", "Normal ECG", "Sinus rhythm",
                     "Slight left axis deviation",
                     "T-wave abnormality, possible lateral ischemia",
                     "Clockwise rotation"]
    },

    16: {
        'meta': {'rhythm': "Sinus rhythm",
                 'notes': ["Borderline ECG",
                           "Left anterior fascicular block",
                           "Nonspecific intraventricular conduction block",
                           "Moderate left axis deviation",
                           "T-wave abnormality (possible lateral ischemia)",
                           "Clockwise rotation"]},
        'vitals': {'HR': 99, 'PR': 152, 'QRS': 149,
                   'QT': 398, 'QTc': 466,
                   'P_ax': 96, 'QRS_ax': 131, 'T_ax': 28},
        'voltages': {'rv5': 0.097, 'sv1': 1.371, 'sokolow': 1.468},
        'findings': ["Borderline ECG", "Left anterior fascicular block",
                     "Nonspecific intraventricular conduction block",
                     "Moderate left axis deviation",
                     "T-wave abnormality, possible lateral ischemia",
                     "Clockwise rotation"]
    },

    17: {
        'meta': {'rhythm': "Sinus rhythm",
                 'notes': ["Borderline ECG", "Sinus tachycardia",
                           "Poor R-wave progression",
                           "ST elevation (early repolarization)"]},
        'vitals': {'HR': 127, 'PR': 133, 'QRS': 83,
                   'QT': 298, 'QTc': 415,
                   'P_ax': 71, 'QRS_ax': 47, 'T_ax': 40},
        'voltages': {'rv5': 0.543, 'sv1': 1.449, 'sokolow': 1.992},
        'findings': ["Borderline ECG", "Sinus rhythm", "Sinus tachycardia",
                     "Poor R-wave progression",
                     "ST elevation — early repolarization"]
    },

    18: {
        'meta': {'rhythm': "Sinus rhythm",
                 'notes': ["Borderline ECG", "Normal ECG", "Clockwise rotation"]},
        'vitals': {'HR': 62, 'PR': 172, 'QRS': 104,
                   'QT': 388, 'QTc': 392,
                   'P_ax': 28, 'QRS_ax': 36, 'T_ax': 26},
        'voltages': {'rv5': 0.374, 'sv1': 0.706, 'sokolow': 1.080},
        'findings': ["Borderline ECG", "Sinus rhythm", "Normal ECG",
                     "Clockwise rotation"]
    },

    19: {
        'meta': {'rhythm': "Sinus rhythm",
                 'notes': ["Abnormal ECG",
                           "Possible inferior MI (old)",
                           "Moderate ST depression"]},
        'vitals': {'HR': 121, 'PR': 98, 'QRS': 95,
                   'QT': 320, 'QTc': 427,
                   'P_ax': 91, 'QRS_ax': 53, 'T_ax': 17},
        'voltages': {'rv5': 0.873, 'sv1': 0.399, 'sokolow': 1.272},
        'findings': ["Abnormal ECG", "Sinus rhythm",
                     "Possible inferior myocardial infarction (old)",
                     "Moderate ST depression"]
    },

    20: {
        'meta': {'rhythm': "Sinus rhythm",
                 'notes': ["Abnormal ECG", "Minimal ST depression"]},
        'vitals': {'HR': 92, 'PR': 156, 'QRS': 94,
                   'QT': 326, 'QTc': 382,
                   'P_ax': 57, 'QRS_ax': 35, 'T_ax': 103},
        'voltages': {'rv5': 2.151, 'sv1': 1.222, 'sokolow': 3.373},
        'findings': ["Abnormal ECG", "Sinus rhythm", "Minimal ST depression"]
    },

    21: {
        'meta': {'rhythm': "Sinus rhythm",
                 'notes': ["Abnormal ECG"]},
        'vitals': {'HR': 73, 'PR': 170, 'QRS': 90,
                   'QT': 387, 'QTc': 410,
                   'P_ax': 45, 'QRS_ax': 58, 'T_ax': 35},
        'voltages': {'rv5': 1.865, 'sv1': 0.723, 'sokolow': 2.588},
        'findings': ["Abnormal ECG", "Sinus rhythm"]
    },

    22: {
        'meta': {'rhythm': "Sinus rhythm",
                 'notes': ["Normal ECG"]},
        'vitals': {'HR': 82, 'PR': 156, 'QRS': 81,
                   'QT': 374, 'QTc': 413,
                   'P_ax': 58, 'QRS_ax': 20, 'T_ax': 56},
        'voltages': {'rv5': 1.051, 'sv1': 0.581, 'sokolow': 1.632},
        'findings': ["Normal ECG", "Sinus rhythm"]
    },

    23: {
        'meta': {'rhythm': "Sinus rhythm",
                 'notes': ["Normal ECG"]},
        'vitals': {'HR': 78, 'PR': 145, 'QRS': 88,
                   'QT': 371, 'QTc': 403,
                   'P_ax': 30, 'QRS_ax': 32, 'T_ax': 43},
        'voltages': {'rv5': 1.053, 'sv1': 0.624, 'sokolow': 1.677},
        'findings': ["Normal ECG", "Sinus rhythm"]
    }
}