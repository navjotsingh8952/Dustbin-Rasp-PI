import time

import RPi.GPIO as GPIO

# GPIO Pin Setup (Using Board Numbering)
TRIG = 23  # Physical pin 16 (GPIO 23)
ECHO = 24  # Physical pin 18 (GPIO 24)
MOTOR_IN1 = 16  # Physical pin 22 (GPIO 16)
MOTOR_IN2 = 20  # Physical pin 24 (GPIO 20)

# GPIO Mode
GPIO.setmode(GPIO.BCM)  # Use physical pin numbering

# Set up ultrasonic sensor pins
GPIO.setup(TRIG, GPIO.OUT)
GPIO.setup(ECHO, GPIO.IN)

# Set up motor pins
GPIO.setup(MOTOR_IN1, GPIO.OUT)
GPIO.setup(MOTOR_IN2, GPIO.OUT)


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


def motor_clockwise():
    """
    Rotate the motor clockwise.
    """
    GPIO.output(MOTOR_IN1, GPIO.HIGH)
    GPIO.output(MOTOR_IN2, GPIO.LOW)
    print("Motor rotating clockwise")


def motor_anticlockwise():
    """
    Rotate the motor counter-clockwise.
    """
    GPIO.output(MOTOR_IN1, GPIO.LOW)
    GPIO.output(MOTOR_IN2, GPIO.HIGH)
    print("Motor rotating counter-clockwise")


def stop_motor():
    """
    Stop the motor.
    """
    GPIO.output(MOTOR_IN1, GPIO.LOW)
    GPIO.output(MOTOR_IN2, GPIO.LOW)
    print("Motor stopped")


try:
    while True:
        distance = measure_distance()
        print(f"Distance: {distance} cm")

        if distance < 20:
            motor_clockwise()
            time.sleep(2)  # Rotate clockwise for 2 seconds
            motor_anticlockwise()
            time.sleep(2)  # Rotate counter-clockwise for 2 seconds
            stop_motor()
        else:
            stop_motor()
        time.sleep(1)  # Delay before the next reading

except KeyboardInterrupt:
    print("Program interrupted by the user.")
finally:
    GPIO.cleanup()
    print("GPIO cleanup done.")
