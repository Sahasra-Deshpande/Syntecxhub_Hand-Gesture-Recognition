import cv2
import mediapipe as mp
import time
import pyautogui

# Initialize MediaPipe
mp_hands = mp.solutions.hands
hands = mp_hands.Hands(
    static_image_mode=False,
    max_num_hands=1,
    min_detection_confidence=0.7,
    min_tracking_confidence=0.7
)
mp_draw = mp.solutions.drawing_utils

# Finger counting function
def count_fingers(hand_landmarks):
    tips = [4, 8, 12, 16, 20]
    fingers = []

    # Thumb
    if hand_landmarks.landmark[tips[0]].x < hand_landmarks.landmark[tips[0] - 1].x:
        fingers.append(1)
    else:
        fingers.append(0)

    # Other fingers
    for tip in tips[1:]:
        if hand_landmarks.landmark[tip].y < hand_landmarks.landmark[tip - 2].y:
            fingers.append(1)
        else:
            fingers.append(0)

    return fingers.count(1)

# Start webcam (DirectShow fix)
cap = cv2.VideoCapture(0, cv2.CAP_DSHOW)
time.sleep(2)

if not cap.isOpened():
    print("❌ Camera not opening")
    exit()
else:
    print("✅ Camera opened")

# Control delay
last_action_time = 0

while True:
    success, img = cap.read()

    if not success:
        print("❌ Frame not captured")
        break

    img = cv2.flip(img, 1)
    img_rgb = cv2.cvtColor(img, cv2.COLOR_BGR2RGB)
    results = hands.process(img_rgb)

    if results.multi_hand_landmarks:
        for hand_landmarks in results.multi_hand_landmarks:
            mp_draw.draw_landmarks(img, hand_landmarks, mp_hands.HAND_CONNECTIONS)

            fingers = count_fingers(hand_landmarks)

            current_time = time.time()

            if current_time - last_action_time > 1:  # delay to avoid spam
                if fingers == 0:
                    gesture = "Fist ✊"
                    pyautogui.press("space")  # Play/Pause

                elif fingers == 5:
                    gesture = "Open Palm ✋"
                    pyautogui.press("volumeup")

                elif fingers == 1:
                    gesture = "Thumbs Up 👍"
                    pyautogui.press("volumedown")

                else:
                    gesture = f"Fingers: {fingers}"

                last_action_time = current_time
            else:
                # Show gesture without triggering action
                if fingers == 0:
                    gesture = "Fist ✊"
                elif fingers == 5:
                    gesture = "Open Palm ✋"
                elif fingers == 1:
                    gesture = "Thumbs Up 👍"
                else:
                    gesture = f"Fingers: {fingers}"

            cv2.putText(img, gesture, (50, 60),
                        cv2.FONT_HERSHEY_SIMPLEX, 1,
                        (0, 255, 0), 2)

    cv2.imshow("Hand Gesture Control System", img)

    # Exit on ESC
    if cv2.waitKey(1) & 0xFF == 27:
        break

cap.release()
cv2.destroyAllWindows()