import cv2
import numpy as np
import matplotlib.pyplot as plt
from scipy.signal import find_peaks
from scipy.ndimage import gaussian_filter1d
import pandas as pd
import os

LEAD_NAMES = {
    1: "Lead I", 2: "Lead V1", 3: "Lead II", 4: "Lead V2", 
    5: "Lead III", 6: "Lead V3", 7: "Lead aVR", 8: "Lead V4", 
    9: "Lead aVL", 10: "Lead V5", 11: "Lead aVF", 12: "Lead V6"
}

class ECGPreprocessor:
    def __init__(self):
        self.grid_threshold = 0.94
        
    def calculate_scales(self, image):
        try:
            hsv = cv2.cvtColor(image, cv2.COLOR_BGR2HSV)
            mask = cv2.inRange(hsv, np.array([0, 50, 50]), np.array([180, 255, 255]))
            
            # X-Axis (Time)
            vert_proj = np.sum(mask, axis=0)
            v_peaks, _ = find_peaks(vert_proj, height=np.max(vert_proj)*0.1, distance=5)
            
            pps = 0
            if len(v_peaks) > 5:
                px_box = np.median(np.diff(v_peaks))
                if px_box < 25: pps = px_box / 0.04
                else: pps = px_box / 0.2
            
            if pps < 50 or pps > 1000:
                 width = image.shape[1]
                 pps = width / 10.4 if width > 1500 else 200.0

            # Y-Axis (Voltage)
            horiz_proj = np.sum(mask, axis=1)
            h_peaks, _ = find_peaks(horiz_proj, height=np.max(horiz_proj)*0.1, distance=5)
            
            ppmv = 0
            if len(h_peaks) > 5:
                px_box_y = np.median(np.diff(h_peaks))
                if px_box_y > 25: ppmv = px_box_y / 0.5
                else: ppmv = px_box_y / 0.1
            
            if ppmv == 0: ppmv = pps / 2.5 

            print(f"✅ Scale: {pps:.1f} px/s, {ppmv:.1f} px/mV")
            return pps, ppmv

        except Exception:
            return 200.0, 80.0

    def remove_header(self, image):
        crop_y = int(image.shape[0] * 0.15) 
        return image[crop_y:, :]

    def remove_gridlines(self, image):
        gray = cv2.cvtColor(image, cv2.COLOR_BGR2GRAY)
        _, binary = cv2.threshold(gray, 110, 255, cv2.THRESH_BINARY_INV) 
        kernel = np.ones((2,2), np.uint8)
        return cv2.morphologyEx(binary, cv2.MORPH_OPEN, kernel)

    def extract_waveform_coordinates(self, waveform):
        y, x = np.where(waveform > 0)
        if len(x) == 0: return np.array([])
        df = pd.DataFrame({'x': x, 'y': y})
        return df.groupby('x')['y'].median().reset_index().to_numpy()

    def process_ecg_image(self, image_path):
        image = cv2.imread(image_path)
        if image is None: raise ValueError("Invalid Image")

        pps, ppmv = self.calculate_scales(image)
        cropped = self.remove_header(image)
        binary = self.remove_gridlines(cropped)
        
        # Layout Detection
        proj = np.sum(binary, axis=1)
        smooth = gaussian_filter1d(proj.astype(float), sigma=15)
        peaks, _ = find_peaks(smooth, height=np.max(smooth)*0.1, distance=binary.shape[0]//12)
        row_centers = sorted(peaks)
        num_rows = len(row_centers)

        row_bounds = []
        avg_h = np.mean(np.diff(row_centers)) if num_rows > 1 else binary.shape[0]/6
        for r in row_centers:
            row_bounds.append((max(0, int(r - avg_h*0.4)), min(binary.shape[0], int(r + avg_h*0.4))))

        leads = {}
        
        # 3x4 Detection
        if 3 <= num_rows <= 4:
            print("✅ Layout: 3x4")
            lead_map = [["I", "aVR", "V1", "V4"], ["II", "aVL", "V2", "V5"], ["III", "aVF", "V3", "V6"]]
            width = binary.shape[1]
            col_width = width // 4
            
            for i in range(min(3, len(row_bounds))):
                y_s, y_e = row_bounds[i]
                row_img = binary[y_s:y_e, :]
                for col in range(4):
                    crop = row_img[:, col*col_width : (col+1)*col_width]
                    if col == 0: crop = crop[:, int(col_width*0.1):]
                    leads[lead_map[i][col]] = self.extract_waveform_coordinates(crop)
            
            if num_rows == 4:
                y_s, y_e = row_bounds[3]
                leads['II_Long'] = self.extract_waveform_coordinates(binary[y_s:y_e, :])

        # 6x2 Detection
        else:
            print("✅ Layout: 6x2")
            lead_pairs = [("I", "V1"), ("II", "V2"), ("III", "V3"), ("aVR", "V4"), ("aVL", "V5"), ("aVF", "V6")]
            mid = binary.shape[1] // 2
            for i, (y_s, y_e) in enumerate(row_bounds):
                if i >= 6: break
                row_img = binary[y_s:y_e, :]
                left = row_img[:, :mid]
                right = row_img[:, mid:]
                left = left[:, int(mid*0.1):]
                leads[lead_pairs[i][0]] = self.extract_waveform_coordinates(left)
                leads[lead_pairs[i][1]] = self.extract_waveform_coordinates(right)

        return {'leads': leads, 'pps': pps, 'ppmv': ppmv}

# --- OUTPUT FUNCTIONS ---

def save_plot_image(results, output_path):
    leads = results['leads']
    if not leads: return
    plt.switch_backend('Agg')
    fig, axes = plt.subplots(3, 4, figsize=(12, 6))
    axes = axes.flatten()
    labels = ["I", "II", "III", "aVR", "aVL", "aVF", "V1", "V2", "V3", "V4", "V5", "V6"]
    
    for i, name in enumerate(labels):
        ax = axes[i]
        if name in leads:
            d = leads[name]
            if d.size > 0:
                 # Flip Y for plotting
                ax.plot(d[:,0], -1*d[:,1], 'k-', lw=0.8)
            ax.set_title(name, color='blue', fontsize=8, loc='left')
        ax.axis('off')
    plt.tight_layout()
    plt.savefig(output_path)
    plt.close()

def export_waveforms_to_rhythmiq_csv(results, output_dir):
    leads_data = results['leads']
    pps, ppmv = results['pps'], results['ppmv']
    target_samples = 1000
    csv_data = {}
    std_leads = ["I", "II", "III", "aVR", "aVL", "aVF", "V1", "V2", "V3", "V4", "V5", "V6"]
    
    for name in std_leads:
        if name == "II" and "II_Long" in leads_data: raw = leads_data["II_Long"]
        elif name in leads_data: raw = leads_data[name]
        else: raw = np.array([])
            
        if raw.size > 10:
            x, y = raw[:, 0], -1 * raw[:, 1]
            t_sec = x / pps
            
            # Interpolate to 100Hz
            t_new = np.linspace(0, np.max(t_sec), int(np.max(t_sec)*100))
            y_new = np.interp(t_new, t_sec, y)
            
            # CRITICAL: Convert to real mV (Centering around median)
            y_mv = (y_new - np.median(y_new)) / ppmv
            
            # Pad/Tile to 1000
            needed = 1000
            if len(y_mv) < needed:
                reps = int(np.ceil(needed/len(y_mv)))
                y_final = np.tile(y_mv, reps)[:needed]
            else:
                y_final = y_mv[:needed]
            
            csv_data[name] = y_final
        else:
            csv_data[name] = np.zeros(target_samples)

    df = pd.DataFrame(csv_data)
    df = df[std_leads]
    df.to_csv(os.path.join(output_dir, "ECG_rhythmiq.csv"), index=False)
    return df