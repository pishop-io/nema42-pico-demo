from machine import Pin, ADC
import time

step_pin = Pin(21, Pin.OUT)
dir_pin = Pin(20, Pin.OUT)

# Default pins to LOW state
step_pin.value(0)
dir_pin.value(0)

potentiometer = ADC(Pin(28))

# Gearing Parameters
steps_per_rev = 1600 # Steps per 360 degrees on motor
total_turns = 10 # Total turns for potentiometer
max_motor_steps = steps_per_rev * total_turns 

deadband_steps = 15 # Dead zone/band step count. Prevents jitter on the motor

def get_stable_reading():
    total = 0
    for _ in range(20):
        total += potentiometer.read_u16()
    return total // 20

print("Waking up and reading starting position...")
smoothed_pot_val = get_stable_reading()
current_motor_position = int((smoothed_pot_val / 65535.0) * max_motor_steps)

# Speed and braking tuning
min_delay_us = 100
max_delay_us = 4000
braking_steps = 100 # Amount of steps it takes to stop from top speed

print("Motor control loop active.")
print("Press Ctrl+C to stop.")

try:
    while True:
        raw_val = get_stable_reading()
        
        smoothed_pot_val = (smoothed_pot_val * 0.70) + (raw_val * 0.30)
        
        target_position = int((smoothed_pot_val / 65535.0) * max_motor_steps)
        distance_to_target = target_position - current_motor_position
        
        if abs(distance_to_target) > deadband_steps:
            if distance_to_target > 0:
                dir_pin.value(0)  
                current_motor_position += 1
            else:
                dir_pin.value(1)  
                current_motor_position -= 1
                
            # Dynamic braking math
            effective_distance = min(abs(distance_to_target), braking_steps)
            speed_factor = 1.0 - (effective_distance / float(braking_steps)) 
            current_delay = int(min_delay_us + ((max_delay_us - min_delay_us) * speed_factor))
            
            step_pin.value(1)
            time.sleep_us(100)
            step_pin.value(0)
            
            time.sleep_us(current_delay)
            
        else:
            time.sleep_ms(1)

except KeyboardInterrupt:
    print("\nMotor safely powered down.")
finally:
    step_pin.value(0)
    dir_pin.value(0)
