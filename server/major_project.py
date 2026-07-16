import cv2
import numpy as np
from scipy.signal import butter, filtfilt, detrend
import matplotlib.pyplot as plt
import time
from collections import deque

# ============================================================
# PULSE DETECTION FROM FACIAL VIDEO
# Based on Eulerian Video Magnification Principles
# ============================================================

# -------------------------------
# Bandpass filter function
# -------------------------------
def bandpass(signal, low, high, fs, order=2):
    """Apply a Butterworth bandpass filter to keep only pulse-range frequencies."""
    nyq = 0.5 * fs
    low_norm = low / nyq
    high_norm = high / nyq
    # Clamp to valid range (0, 1)
    low_norm = max(low_norm, 0.01)
    high_norm = min(high_norm, 0.99)
    b, a = butter(order, [low_norm, high_norm], btype='band')
    return filtfilt(b, a, signal)


# -------------------------------
# BPM estimation function (reusable)
# -------------------------------
def estimate_bpm(signal_array, fps, low_freq=0.8, high_freq=3.0):
    """
    Estimate BPM from a green-channel signal using FFT.
    Returns (bpm, confidence) or (None, 0) if estimation fails.
    """
    if len(signal_array) < int(fps * 3):
        return None, 0

    try:
        # Detrend to remove slow lighting drift
        sig = detrend(signal_array, type='linear')

        # Normalize
        sig = sig - np.mean(sig)

        # Skip if signal is flat (no useful data)
        if np.std(sig) < 0.01:
            return None, 0

        # Bandpass filter
        filtered = bandpass(sig, low_freq, high_freq, fps)

        # FFT
        fft_vals = np.fft.fft(filtered)
        freqs = np.fft.fftfreq(len(filtered), d=1.0 / fps)

        # Keep only valid pulse range
        mask = (freqs >= low_freq) & (freqs <= high_freq)

        if not np.any(mask):
            return None, 0

        magnitudes = np.abs(fft_vals[mask])
        peak_idx = np.argmax(magnitudes)
        peak_freq = freqs[mask][peak_idx]
        peak_magnitude = magnitudes[peak_idx]

        # Confidence: ratio of peak to average magnitude
        avg_magnitude = np.mean(magnitudes)
        confidence = min((peak_magnitude / avg_magnitude) / 5.0, 1.0) if avg_magnitude > 0 else 0

        bpm = peak_freq * 60.0
        return bpm, confidence

    except Exception:
        return None, 0


# -------------------------------
# ROI smoother (reduces jitter)
# -------------------------------
class ROISmoother:
    """Smooths face detection coordinates to reduce frame-to-frame jitter."""

    def __init__(self, alpha=0.3):
        self.alpha = alpha  # smoothing factor (lower = smoother)
        self.smooth_x = None
        self.smooth_y = None
        self.smooth_w = None
        self.smooth_h = None

    def update(self, x, y, w, h):
        if self.smooth_x is None:
            self.smooth_x = float(x)
            self.smooth_y = float(y)
            self.smooth_w = float(w)
            self.smooth_h = float(h)
        else:
            self.smooth_x = self.alpha * x + (1 - self.alpha) * self.smooth_x
            self.smooth_y = self.alpha * y + (1 - self.alpha) * self.smooth_y
            self.smooth_w = self.alpha * w + (1 - self.alpha) * self.smooth_w
            self.smooth_h = self.alpha * h + (1 - self.alpha) * self.smooth_h

        return (
            int(self.smooth_x),
            int(self.smooth_y),
            int(self.smooth_w),
            int(self.smooth_h),
        )


# -------------------------------
# Settings
# -------------------------------
TARGET_FPS = 30
RECORD_SECONDS = 20
SLIDING_WINDOW_SECONDS = 10  # use last 10 seconds for BPM estimation
BPM_HISTORY_SIZE = 5  # average last 5 BPM readings for stability

# Frequency range for pulse (BPM 48–180)
LOW_FREQ = 0.8
HIGH_FREQ = 3.0

# -------------------------------
# Face detector
# -------------------------------
face_cascade = cv2.CascadeClassifier(
    cv2.data.haarcascades + "haarcascade_frontalface_default.xml"
)

if face_cascade.empty():
    print("Error: Could not load Haar Cascade face detector.")
    exit()

# -------------------------------
# Open webcam (with DirectShow for Windows)
# -------------------------------
cap = cv2.VideoCapture(0, cv2.CAP_DSHOW)

if not cap.isOpened():
    print("Error: Could not open webcam.")
    print("Make sure no other app is using the camera.")
    exit()

# Set webcam properties
cap.set(cv2.CAP_PROP_FRAME_WIDTH, 640)
cap.set(cv2.CAP_PROP_FRAME_HEIGHT, 480)
cap.set(cv2.CAP_PROP_FPS, TARGET_FPS)

frame_width = int(cap.get(cv2.CAP_PROP_FRAME_WIDTH)) or 640
frame_height = int(cap.get(cv2.CAP_PROP_FRAME_HEIGHT)) or 480

# -------------------------------
# Video writer
# -------------------------------
fourcc = cv2.VideoWriter_fourcc(*'XVID')
out = cv2.VideoWriter('output.avi', fourcc, TARGET_FPS, (frame_width, frame_height))

# -------------------------------
# Variables
# -------------------------------
green_signal = []
timestamps = []  # for real FPS calculation
bpm_history = deque(maxlen=BPM_HISTORY_SIZE)
roi_smoother = ROISmoother(alpha=0.3)

current_bpm = 0
confidence = 0
frame_count = 0
face_detected = False
num_frames_to_collect = TARGET_FPS * RECORD_SECONDS

print("=" * 50)
print("  PULSE DETECTION - NON-CONTACT")
print("=" * 50)
print(f"Recording for {RECORD_SECONDS} seconds...")
print("Sit still and look at the camera.")
print("Press ESC to stop early.")
print("=" * 50)

# -------------------------------
# Main loop
# -------------------------------
start_time = time.time()

while frame_count < num_frames_to_collect:
    ret, frame = cap.read()
    if not ret:
        print("Error: Could not read frame from webcam.")
        break

    # Record timestamp for real FPS
    timestamps.append(time.time())

    # Flip for mirror view
    frame = cv2.flip(frame, 1)

    # Convert to grayscale for face detection
    gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)

    # Detect faces
    faces = face_cascade.detectMultiScale(
        gray,
        scaleFactor=1.1,
        minNeighbors=5,
        minSize=(100, 100),
    )

    face_detected = len(faces) > 0

    if face_detected:
        x, y, w, h = faces[0]

        # Smooth ROI coordinates to reduce jitter
        x, y, w, h = roi_smoother.update(x, y, w, h)

        # Forehead ROI: upper-middle part of face
        roi_x1 = max(0, x + int(0.2 * w))
        roi_x2 = min(frame.shape[1], x + int(0.8 * w))
        roi_y1 = max(0, y + int(0.05 * h))
        roi_y2 = min(frame.shape[0], y + int(0.25 * h))

        roi = frame[roi_y1:roi_y2, roi_x1:roi_x2]

        # Draw face rectangle (blue)
        cv2.rectangle(frame, (x, y), (x + w, y + h), (255, 200, 0), 2)

        # Draw forehead ROI rectangle (green)
        cv2.rectangle(frame, (roi_x1, roi_y1), (roi_x2, roi_y2), (0, 255, 0), 2)
        cv2.putText(frame, "Forehead ROI", (roi_x1, roi_y1 - 5),
                    cv2.FONT_HERSHEY_SIMPLEX, 0.4, (0, 255, 0), 1)

        # Extract mean green value from ROI
        if roi.size > 0:
            green_mean = np.mean(roi[:, :, 1])
            green_signal.append(green_mean)

            # Calculate real FPS from timestamps
            if len(timestamps) > 10:
                real_fps = len(timestamps) / (timestamps[-1] - timestamps[0])
            else:
                real_fps = TARGET_FPS

            # Estimate BPM using sliding window (last N seconds only)
            window_size = int(real_fps * SLIDING_WINDOW_SECONDS)
            if len(green_signal) > int(real_fps * 5):
                # Use only the recent window
                window = green_signal[-window_size:] if len(green_signal) > window_size else green_signal
                signal_array = np.array(window)

                bpm_estimate, conf = estimate_bpm(signal_array, real_fps, LOW_FREQ, HIGH_FREQ)

                if bpm_estimate is not None and 40 < bpm_estimate < 200:
                    bpm_history.append(bpm_estimate)
                    confidence = conf

                # Smoothed BPM (average of recent estimates)
                if len(bpm_history) > 0:
                    current_bpm = np.mean(bpm_history)

    # ---- Draw UI on frame ----

    # Semi-transparent overlay bar at top
    overlay = frame.copy()
    cv2.rectangle(overlay, (0, 0), (frame_width, 100), (0, 0, 0), -1)
    frame = cv2.addWeighted(overlay, 0.6, frame, 0.4, 0)

    # BPM display
    bpm_text = f"BPM: {int(current_bpm)}" if current_bpm > 0 else "BPM: --"
    bpm_color = (0, 255, 0) if confidence > 0.3 else (0, 255, 255) if current_bpm > 0 else (100, 100, 100)
    cv2.putText(frame, bpm_text, (15, 45), cv2.FONT_HERSHEY_SIMPLEX, 1.2, bpm_color, 3)

    # Signal quality bar
    bar_x = 220
    bar_width = 150
    bar_height = 15
    cv2.putText(frame, "Signal:", (bar_x, 38), cv2.FONT_HERSHEY_SIMPLEX, 0.5, (200, 200, 200), 1)
    cv2.rectangle(frame, (bar_x + 55, 25), (bar_x + 55 + bar_width, 25 + bar_height), (80, 80, 80), -1)
    filled = int(bar_width * confidence)
    bar_color = (0, 255, 0) if confidence > 0.5 else (0, 255, 255) if confidence > 0.2 else (0, 0, 255)
    cv2.rectangle(frame, (bar_x + 55, 25), (bar_x + 55 + filled, 25 + bar_height), bar_color, -1)

    # Face status
    status_text = "Face: Detected" if face_detected else "Face: Not Found"
    status_color = (0, 255, 0) if face_detected else (0, 0, 255)
    cv2.putText(frame, status_text, (15, 75), cv2.FONT_HERSHEY_SIMPLEX, 0.5, status_color, 1)

    # Progress bar
    elapsed = frame_count / num_frames_to_collect
    progress_text = f"Progress: {int(elapsed * 100)}%  |  Frame {frame_count + 1}/{num_frames_to_collect}"
    cv2.putText(frame, progress_text, (15, 93), cv2.FONT_HERSHEY_SIMPLEX, 0.45, (200, 200, 200), 1)

    # Real FPS display
    if len(timestamps) > 10:
        real_fps_display = len(timestamps) / (timestamps[-1] - timestamps[0])
        cv2.putText(frame, f"FPS: {real_fps_display:.0f}", (frame_width - 100, 93),
                    cv2.FONT_HERSHEY_SIMPLEX, 0.45, (200, 200, 200), 1)

    # Mini signal graph overlay (bottom-right corner)
    if len(green_signal) > 30:
        graph_w, graph_h = 200, 60
        graph_x = frame_width - graph_w - 15
        graph_y = frame_height - graph_h - 15

        # Semi-transparent background for graph
        overlay2 = frame.copy()
        cv2.rectangle(overlay2, (graph_x - 5, graph_y - 20), (graph_x + graph_w + 5, graph_y + graph_h + 5),
                       (0, 0, 0), -1)
        frame = cv2.addWeighted(overlay2, 0.5, frame, 0.5, 0)

        cv2.putText(frame, "Pulse Signal", (graph_x, graph_y - 5),
                    cv2.FONT_HERSHEY_SIMPLEX, 0.35, (0, 255, 0), 1)

        # Plot last 100 samples
        recent = green_signal[-100:]
        recent_arr = np.array(recent)
        recent_arr = recent_arr - np.mean(recent_arr)
        if np.max(np.abs(recent_arr)) > 0:
            recent_arr = recent_arr / np.max(np.abs(recent_arr))

        for i in range(1, len(recent_arr)):
            x1 = graph_x + int((i - 1) * graph_w / len(recent_arr))
            x2 = graph_x + int(i * graph_w / len(recent_arr))
            y1 = graph_y + graph_h // 2 - int(recent_arr[i - 1] * graph_h * 0.4)
            y2 = graph_y + graph_h // 2 - int(recent_arr[i] * graph_h * 0.4)
            cv2.line(frame, (x1, y1), (x2, y2), (0, 255, 0), 1)

    # Write frame to output video
    out.write(frame)

    # Show live window
    cv2.imshow("Pulse Detection - Non Contact", frame)

    frame_count += 1

    # Stop on ESC key
    if cv2.waitKey(1) & 0xFF == 27:
        break

# -------------------------------
# Cleanup
# -------------------------------
cap.release()
out.release()
cv2.destroyAllWindows()

total_time = time.time() - start_time
actual_fps = frame_count / total_time if total_time > 0 else TARGET_FPS

print(f"\nRecording finished. ({frame_count} frames in {total_time:.1f}s)")
print(f"Actual FPS: {actual_fps:.1f}")
print(f"Saved processed video as: output.avi")

# -------------------------------
# Final analysis and plots
# -------------------------------
if len(green_signal) > int(actual_fps * 5):
    signal_array = np.array(green_signal)

    # Detrend
    signal_detrended = detrend(signal_array, type='linear')
    signal_detrended = signal_detrended - np.mean(signal_detrended)

    try:
        filtered = bandpass(signal_detrended, LOW_FREQ, HIGH_FREQ, actual_fps)

        fft_vals = np.fft.fft(filtered)
        freqs = np.fft.fftfreq(len(filtered), d=1.0 / actual_fps)

        mask = (freqs >= LOW_FREQ) & (freqs <= HIGH_FREQ)

        if np.any(mask):
            peak_freq = freqs[mask][np.argmax(np.abs(fft_vals[mask]))]
            final_bpm = peak_freq * 60
            print(f"\n{'=' * 50}")
            print(f"  FINAL ESTIMATED BPM: {final_bpm:.1f}")
            print(f"{'=' * 50}")

            # Create comprehensive plot
            fig, axes = plt.subplots(2, 2, figsize=(14, 8))
            fig.suptitle(f"Pulse Detection Results  |  Estimated BPM: {final_bpm:.1f}",
                         fontsize=14, fontweight='bold')

            time_axis = np.arange(len(signal_array)) / actual_fps

            # Plot 1: Raw green signal
            axes[0, 0].plot(time_axis, signal_array, color='green', linewidth=0.8)
            axes[0, 0].set_title("Raw Green Channel Signal")
            axes[0, 0].set_xlabel("Time (seconds)")
            axes[0, 0].set_ylabel("Mean Green Intensity")
            axes[0, 0].grid(True, alpha=0.3)

            # Plot 2: Filtered pulse signal
            time_axis_filtered = np.arange(len(filtered)) / actual_fps
            axes[0, 1].plot(time_axis_filtered, filtered, color='red', linewidth=0.8)
            axes[0, 1].set_title("Filtered Pulse Signal (0.8–3.0 Hz)")
            axes[0, 1].set_xlabel("Time (seconds)")
            axes[0, 1].set_ylabel("Amplitude")
            axes[0, 1].grid(True, alpha=0.3)

            # Plot 3: FFT Spectrum
            positive_mask = (freqs > 0) & (freqs <= 5)
            axes[1, 0].plot(freqs[positive_mask] * 60, np.abs(fft_vals[positive_mask]),
                            color='blue', linewidth=0.8)
            axes[1, 0].axvline(x=final_bpm, color='red', linestyle='--', label=f'Peak: {final_bpm:.1f} BPM')
            axes[1, 0].axvspan(LOW_FREQ * 60, HIGH_FREQ * 60, alpha=0.1, color='green', label='Valid Range')
            axes[1, 0].set_title("FFT Frequency Spectrum")
            axes[1, 0].set_xlabel("BPM")
            axes[1, 0].set_ylabel("Magnitude")
            axes[1, 0].legend()
            axes[1, 0].grid(True, alpha=0.3)

            # Plot 4: Raw vs Filtered comparison (zoomed)
            zoom_start = int(2 * actual_fps)
            zoom_end = min(int(7 * actual_fps), len(filtered))
            if zoom_end > zoom_start:
                t_zoom = np.arange(zoom_start, zoom_end) / actual_fps
                raw_zoom = signal_detrended[zoom_start:zoom_end]
                filt_zoom = filtered[zoom_start:zoom_end]

                # Normalize both for comparison
                if np.std(raw_zoom) > 0:
                    raw_zoom = raw_zoom / np.std(raw_zoom)
                if np.std(filt_zoom) > 0:
                    filt_zoom = filt_zoom / np.std(filt_zoom)

                axes[1, 1].plot(t_zoom, raw_zoom, color='gray', alpha=0.5, label='Raw (detrended)')
                axes[1, 1].plot(t_zoom, filt_zoom, color='red', linewidth=1.5, label='Filtered')
                axes[1, 1].set_title("Raw vs Filtered (5-second zoom)")
                axes[1, 1].set_xlabel("Time (seconds)")
                axes[1, 1].set_ylabel("Normalized Amplitude")
                axes[1, 1].legend()
                axes[1, 1].grid(True, alpha=0.3)

            plt.tight_layout()
            plt.savefig("pulse_analysis.png", dpi=150)
            print("Saved analysis plot as: pulse_analysis.png")
            plt.show()

        else:
            print("Could not find pulse frequency in valid range.")

    except Exception as e:
        print(f"Final analysis error: {e}")
else:
    print("Not enough signal collected. Keep face visible and try again.")