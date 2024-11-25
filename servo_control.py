import time

import RPi.GPIO as GPIO


def set_angle(pwm, angle):
    """
    Set the servo motor to the specified angle.
    """
    duty = 2 + (angle / 18)  # Map angle to duty cycle (2% to 12%)
    GPIO.output(servo_pin, True)
    pwm.ChangeDutyCycle(duty)
    time.sleep(0.5)  # Allow servo to reach position
    GPIO.output(servo_pin, False)
    pwm.ChangeDutyCycle(0)


def move_servo_hold_and_reset(pwm, source_angle, target_angle, hold_time=5):
    """
    Move the servo to the target angle, hold it for hold_time seconds,
    then return it to the initial position (assumed to be 0 degrees).
    """
    try:
        print(f"Moving servo to {target_angle} degrees.")
        set_angle(pwm, target_angle)  # Move to target angle
        print(f"Holding position for {hold_time} seconds.")
        time.sleep(hold_time)  # Hold position for specified time
        print("Returning servo to initial position (0 degrees).")
        set_angle(pwm, source_angle)  # Return to initial position
    except Exception as e:
        print(f"An error occurred: {e}")


if __name__ == "__main__":
    GPIO.setmode(GPIO.BCM)  # Use physical pin numbering
    pwm_objects = []
    for servo_pin in [19, 13, 15]:
        GPIO.setup(servo_pin, GPIO.OUT)
        # Set PWM frequency (50 Hz for most servos)
        pwm = GPIO.PWM(servo_pin, 50)
        pwm.start(0)  # Start PWM with 0% duty cycle
        pwm_objects.append(pwm)

    move_servo_hold_and_reset(pwm_objects[0], source_angle=0, target_angle=90)  # Move to 90 degrees and hold
    move_servo_hold_and_reset(pwm_objects[1], source_angle=0, target_angle=90)  # Move to 90 degrees and hold
    move_servo_hold_and_reset(pwm_objects[2], source_angle=0, target_angle=90)  # Move to 90 degrees and hold
