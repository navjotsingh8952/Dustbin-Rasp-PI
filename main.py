# TensorFlow is required for Keras to work  # Install pillow instead of PIL
import time

import RPi.GPIO as GPIO
import cv2
import numpy as np
from PIL import Image, ImageOps  # Install pillow instead of PIL
from picamera2 import Picamera2
from tensorflow.keras.models import load_model  # TensorFlow is required for Keras to work

from servo_control import move_servo_hold_and_reset


def measure_distance():
    """
    Measure distance using the ultrasonic sensor.
    """
    # Ensure Trigger is low
    GPIO.output(TRIG, False)
    time.sleep(0.1)

    # Send a 10us pulse to trigger
    GPIO.output(TRIG, True)
    time.sleep(0.00001)
    GPIO.output(TRIG, False)

    # Measure the echo time
    while GPIO.input(ECHO) == 0:
        pulse_start = time.time()
    while GPIO.input(ECHO) == 1:
        pulse_end = time.time()

    pulse_duration = pulse_end - pulse_start

    # Calculate distance in cm
    distance = pulse_duration * 17150
    distance = round(distance, 2)  # Round to 2 decimal places
    return distance


if __name__ == '__main__':

    GPIO.setmode(GPIO.BCM)  # Use physical pin numbering
    servo_pins = [19, 13, 15]
    TRIG = 17  # GPIO 17
    ECHO = 27  # GPIO 27

    pins = [17, 27]
    pins.extend(servo_pins)
    picam2 = Picamera2()
    # Set up ultrasonic sensor pins
    GPIO.setup(TRIG, GPIO.OUT)
    GPIO.setup(ECHO, GPIO.IN)
    try:
        pwm_objects = []
        for servo_pin in servo_pins:
            GPIO.setup(servo_pin, GPIO.OUT)
            # Set PWM frequency (50 Hz for most servos)
            pwm = GPIO.PWM(servo_pin, 50)
            pwm.start(0)  # Start PWM with 0% duty cycle
            pwm_objects.append(pwm)

        # Disable scientific notation for clarity
        np.set_printoptions(suppress=True)

        # Load the model
        model = load_model("keras_model.h5", compile=False)

        # Load the labels
        class_names = open("labels.txt", "r").readlines()
        # Initialize the camera
        picam2.preview_configuration.main.size = (640, 480)  # Full screen: 3280x2464
        picam2.preview_configuration.main.format = "RGB888"  # 8 bits
        picam2.start()
        while True:
            distance = measure_distance()
            print(f"Distance {distance}")
            if distance > 30:
                continue
            # Capture the image from the camera
            im = picam2.capture_array()

            # Convert the captured frame to PIL Image
            image = Image.fromarray(cv2.cvtColor(im, cv2.COLOR_BGR2RGB))

            # Resize the image to 224x224 for the model
            size = (224, 224)
            image = ImageOps.fit(image, size, Image.Resampling.LANCZOS)

            # Convert the image to a numpy array
            image_array = np.asarray(image)

            # Normalize the image
            normalized_image_array = (image_array.astype(np.float32) / 127.5) - 1

            # Create a batch and add the image to it
            data = np.ndarray(shape=(1, 224, 224, 3), dtype=np.float32)
            data[0] = normalized_image_array

            # Predict the class
            prediction = model.predict(data, verbose=0)
            index = np.argmax(prediction)
            class_name = class_names[index]
            confidence_score = prediction[0][index]

            print(f"Class: {class_name}, Confidence: {confidence_score:.2f}")
            # Display the prediction result on the frame
            cv2.putText(im, f"Class: {class_name.strip()}, Confidence: {confidence_score:.2f}",
                        (10, 30), cv2.FONT_HERSHEY_SIMPLEX, 0.7, (0, 255, 0), 2)

            move_servo_hold_and_reset(servo_pins[index], pwm_objects[index],
                                      source_angle=0, target_angle=110, hold_time=8)
            # Show the frame with prediction
            if cv2.waitKey(1) & 0xFF == ord('q'):
                break
    except Exception as e:
        # Stop the camera and release resources
        print(f"Error: {e}")

    GPIO.cleanup(pins)
    picam2.stop()
    cv2.destroyAllWindows()
