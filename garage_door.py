from machine import Pin
from machine import Timer
import time

door_command_signal = Pin(22, Pin.OUT)
door_status_signal = Pin(21, Pin.OUT)
door_command_button = Pin(15, Pin.IN, Pin.PULL_UP)
door_sensor = Pin(14, Pin.IN, Pin.PULL_UP)

last_time_press_button = 0
last_time_door_open = 0
last_alert_time = 0
sensor_value = None
DEBOUNCE_TIME_MS = 200
DOOR_OPEN_TIME_ALERT_MS = 5000

def Set_Output_Off(Source):
    door_command_signal.value(0)

def trigger_door_to_open():
    door_command_signal.value(1)
    Output_Timer = Timer(period = 500, mode = Timer.ONE_SHOT, callback = Set_Output_Off)
    
def trigger_door_open_alert():
    global last_alert_time
    if (time.ticks_ms() - last_alert_time) > DOOR_OPEN_TIME_ALERT_MS:
        print("Door open for more than", DOOR_OPEN_TIME_ALERT_MS / 1000, "seconds")
        last_alert_time = time.ticks_ms()   
    
def open_button_callback(pin):
    global last_time_press_button
    if time.ticks_diff(time.ticks_ms(), last_time_press_button) > DEBOUNCE_TIME_MS:
        trigger_door_to_open()
        last_time_press_button = time.ticks_ms()
        
door_command_button.irq(trigger=Pin.IRQ_FALLING, handler=open_button_callback)

while True:
    old_value = sensor_value
    sensor_value = door_sensor.value()
    
    if sensor_value == 1 and sensor_value != old_value:
        door_status_signal.value(1)
        last_time_door_open = time.ticks_ms()
    
    elif sensor_value == 0 and sensor_value != old_value:
        door_status_signal.value(0)
        
    if sensor_value == 1 and (time.ticks_ms() - last_time_door_open) > DOOR_OPEN_TIME_ALERT_MS:
        trigger_door_open_alert()
    
    time.sleep(0.1)
        
