import serial

MCU = 'Arduino UNO'
SERIAL_PORT = 'COM7'
BAUD_RATE = 9600

try:
    mcu = serial.Serial(SERIAL_PORT, BAUD_RATE, timeout=1)
    print(f"Connected to {MCU} on {SERIAL_PORT} at {BAUD_RATE} baud.")
except serial.SerialException as e:
    print(f"Error connecting to {MCU} on {SERIAL_PORT}: {e}")
    mcu = None
    
def normalize_angle(angle, real_min=0, real_max=180, servo_min=0, servo_max=180):
    """
    Normalize an angle from real-world range to servo range.
    Parameters:
        angle (float): The angle in real-world range.
        real_min (float): Minimum of the real-world range.
        real_max (float): Maximum of the real-world range.
        servo_min (float): Minimum of the servo range.
        servo_max (float): Maximum of the servo range.
    Returns:
        float: Normalized angle in servo range.
    """
    if angle < real_min:
        return servo_min
    
    if angle > real_max:
        return servo_max
    
    # Normalize
    normalized = (angle - real_min) / (real_max - real_min)
    servo_angle = normalized * (servo_max - servo_min) + servo_min
    return servo_angle

def send_data(hand_grip: float, elbow_angle: float, base_angle: float):
    """
    Sends 3 servo values to MCU via Serial.
    Parameters:
        hand_grip (float): Value for hand grip servo (0-180).
        elbow_angle (float): Value for elbow angle servo (0-180).
        base_angle (float): Value for base rotation servo (0-180).
    Format: "<hand_grip>;<elbow_angle>;<base_angle>\n"
    Example: "90;180;90\n"
    """
    
    if mcu and mcu.is_open:
        mapped_hand_grip = int(normalize_angle(hand_grip, 0.3, 2.5, 90, 180))
        mapped_elbow_angle = int(normalize_angle(elbow_angle, 10, 150, 0, 180))
        
        command = f"{mapped_hand_grip};{int(mapped_elbow_angle)};{base_angle}\n"
        
        try:
            mcu.write(command.encode('utf-8'))
            print(f"Sent to {MCU}: {command.strip()}")
        except serial.SerialException as e:
            print(f"Error sending data to {MCU}: {e}")
    else:
        print(f"Cannot send data, {MCU} not connected.")
    
    