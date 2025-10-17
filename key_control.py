import time
from pynput import keyboard
from robot_serial import send_data

hand_grip = 0.3
elbow_angle = 0.0
base_angle = 0

velocity = 10

def on_press(key):
    global hand_grip, elbow_angle, base_angle
    
    try:
        if key == keyboard.Key.left:
            print("Left arrow pressed")
            base_angle = max(0, base_angle - velocity)
        elif key == keyboard.Key.right:
            print("Right arrow pressed")
            base_angle = min(180, base_angle + velocity)
        elif key == keyboard.Key.up:
            print("Up arrow pressed")
            elbow_angle = max(elbow_angle - velocity, 10)
        elif key == keyboard.Key.down:
            print("Down arrow pressed")
            elbow_angle = min(elbow_angle + velocity, 150)
        elif key == keyboard.Key.space:
            print("Spacebar pressed")
            hand_grip = 2.8 - hand_grip
        elif key == keyboard.Key.esc:
            print("ESC pressed. Exiting...")
            return False  # This stops the listener
        
        send_data(hand_grip, elbow_angle, base_angle)
        time.sleep(0.05)  # Wait 50ms before next input
        
    except Exception as e:
        print(f"Error: {e}")

print("Listening for arrow keys and spacebar... (Press ESC to quit)")

# Start the global keyboard listener
with keyboard.Listener(on_press=on_press) as listener:
    listener.join()
