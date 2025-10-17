import numpy as np
from robot_serial import send_data

last_hand_grip = 0.0
last_elbow_angle = 0.0

def handle_points(xy):
    """
    Handle the points detected by the model.
    Parameters:
        xy (tensor of shape [9,3]): (x,y,v) - Positions and visibility (softmax version) of 9 keypoints.
    Returns:
        None
    """
    
    global last_hand_grip, last_elbow_angle
    
    xy = xy.numpy()
    print(xy)
    
    fingers_xy = xy[:5] # thumb, pointer, middle, ring, pinky
    palm_xy = xy[5]     
    wrist_xy = xy[6]    
    elbow_xy = xy[7]    
    shoulder_xy = xy[8]
    
    gripped_hand = compute_hand_grip(fingers_xy, palm_xy, wrist_xy)
    elbow_angle = compute_elbow_angle(wrist_xy, elbow_xy, shoulder_xy)
    
    print(f"Hand gripping: {gripped_hand}")
    print(f"Elbow angle: {round(elbow_angle, 2) if elbow_angle is not None else 'Not computable'}")
    
    if gripped_hand is not None:
        last_hand_grip = float(max(0, min(90, gripped_hand)))

    if elbow_angle is not None:
        last_elbow_angle = float(max(0, min(180, elbow_angle)))

    
    send_data(last_hand_grip, last_elbow_angle)
    

def compute_hand_grip(fingers_xy, palm_xy, wrist_xy, visibility_threshold=0.5):
    """
    Determine if the hand is in a gripping position based on keypoints.
    Parameters:
        fingers_xy (tensor of shape [5,3]): Positions (x,y,v) of 5 finger keypoints 
            (In order: thumb, pointer, middle, ring, pinky).
        palm_xy (tensor of shape [3]): Position (x,y,v) of the palm keypoint.
        threshold (float): Distance threshold to consider a finger as gripping.
    Returns:
        bool: True if hand is gripping, False otherwise.
    """
    
    visible_fingers = fingers_xy[fingers_xy[:,2] >= visibility_threshold]  # (n,3) where n <= 5
    if (palm_xy[2] < visibility_threshold 
        or wrist_xy[2] < visibility_threshold 
        or len(visible_fingers) == 0
    ):
        return None
    
    # Check Euclidean distance from each finger to the palm
    distances = np.linalg.norm(fingers_xy[:, :2] - palm_xy[:2], axis=1)  # (n,)
    
    # Consider how far object (the hand) is from camera (z axis)
    reference_distance = np.linalg.norm(palm_xy[:2] - wrist_xy[:2]) # scalar
    if reference_distance == 0:
        return None
    
    # Normalize distances
    distances = distances / reference_distance  
    
    return np.mean(distances)
    
    
def compute_elbow_angle(wrist_xy, elbow_xy, shoulder_xy, visibility_threshold=0.5):
    """
    Compute the angle at the elbow formed by the wrist and shoulder.
    Parameters:
        wrist_xy (tensor of shape [2]): Position (x,y) of the wrist keypoint.
        elbow_xy (tensor of shape [2]): Position (x,y) of the elbow keypoint.
        shoulder_xy (tensor of shape [2]): Position (x,y) of the shoulder keypoint.
    Returns:
        float: Angle at the elbow in degrees.
    """
    
    if ((shoulder_xy[2] < visibility_threshold) 
        or (elbow_xy[2] < visibility_threshold) 
        or (wrist_xy[2] < visibility_threshold)
    ):
        return None
    
    # Vectors
    vec_wrist = wrist_xy[:2] - elbow_xy[:2]      # (2,)
    vec_shoulder = shoulder_xy[:2] - elbow_xy[:2]  # (2,)
    
    # Normalize
    vec_wrist = vec_wrist / np.linalg.norm(vec_wrist)
    vec_shoulder = vec_shoulder / np.linalg.norm(vec_shoulder)
    
    # Compute angle using dot product
    cos_angle = np.clip(np.dot(vec_wrist, vec_shoulder), -1.0, 1.0)
    angle_rad = np.arccos(cos_angle)
    
    # Convert to degrees
    angle_deg = np.degrees(angle_rad)
    
    return angle_deg
    