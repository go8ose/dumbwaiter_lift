import asyncio
import logging
import argparse
import sys
from typing import Callable
from signal import pause
from dataclasses import dataclass, fields
import json


from dumb_waiter.logic import LiftLogicMachine, LiftLogicModel
from dumb_waiter.util import ainput
from dumb_waiter.io import Output, Input
# Support development on non-Linux platforms.
try:
    from dumb_waiter.io_gpiozero import OutPin, InPin
except ImportError:
    from dumb_waiter.io_fake import OutPin, InPin
from dumb_waiter.comms import Comms

@dataclass
class Pins:   
    pinO_drive_lift_up: Output
    pinO_drive_lift_down: Output
    pinO_lock_door_top: Output
    pinO_lock_door_bottom: Output
    pinI_call_pb_top: Input
    pinI_call_pb_bottom: Input
    pinI_lower_limit: Input
    pinI_upper_limit: Input
    pinI_door_closed_level1: Input
    pinI_door_closed_ground: Input
    pinI_estop_top: Input
    pinI_estop_bottom: Input

    def pin_values(self):
        d = {}
        for field in fields(self):
            value = getattr(self, field.name)
            d[value.name] = value.value
        return d

async def get_pins():
   return Pins(
        # Output pins
        pinO_drive_lift_up = OutPin("Drive lift up", "BOARD7", active_high=False),
        pinO_drive_lift_down = OutPin("Drive lift down", "BOARD11", active_high=False),
        pinO_lock_door_top = OutPin("Lock top door", "BOARD31", active_high=False),
        pinO_lock_door_bottom = OutPin("Lock bottom door", "BOARD33", active_high=False),

        # Input pins
        pinI_call_pb_top = InPin("Call button, top", "BOARD13", pull_up=True),
        pinI_call_pb_bottom = InPin("Call button, bottom", "BOARD38", pull_up=True),
        pinI_lower_limit = InPin("Lower limit", "BOARD15", pull_up=True),
        pinI_upper_limit = InPin("Upper limit", "BOARD16", pull_up=True),
        pinI_door_closed_level1 = InPin("Upper door closed", "BOARD18", pull_up=True),
        pinI_door_closed_ground = InPin("Lower door closed", "BOARD22", pull_up=True),
        pinI_estop_top = InPin("Upper ESTOP", "BOARD29", pull_up=True),
        pinI_estop_bottom = InPin("Lower ESTOP", "BOARD40", pull_up=True),
    )


async def start(safety_timer, mqtt_host):

    async with Comms(mqtt_host) as comms:
        pins = await get_pins()

        model = LiftLogicModel(
            estop1=pins.pinI_estop_top,
            estop2=pins.pinI_estop_bottom,
            lower_limit=pins.pinI_lower_limit,
            upper_limit=pins.pinI_upper_limit,
            upper_door_closed=pins.pinI_door_closed_level1,
            lower_door_closed=pins.pinI_door_closed_ground,
            raise_lift=pins.pinO_drive_lift_up,
            lower_lift=pins.pinO_drive_lift_down,
            lock_door_top=pins.pinO_lock_door_top,
            lock_door_bottom=pins.pinO_lock_door_bottom,
            #TODO: use argparser paramter
            safety_time=safety_timer,
        )
        llm = LiftLogicMachine(model)
        
        # Wire up the triggers to the lift logic
        pins.pinI_call_pb_top.falling_edge_callback = lambda: llm.call()
        pins.pinI_call_pb_bottom.falling_edge_callback = lambda: llm.call()
        pins.pinI_lower_limit.rising_edge_callback = lambda: llm.stop_lowering()
        pins.pinI_upper_limit.rising_edge_callback = lambda: llm.stop_rising()
        pins.pinI_door_closed_level1.falling_edge_callback = lambda: llm.door_opens()
        pins.pinI_door_closed_ground.falling_edge_callback = lambda: llm.door_opens()
        pins.pinI_estop_top.rising_edge_callback = lambda: llm.estop_pressed()
        pins.pinI_estop_bottom.rising_edge_callback = lambda: llm.estop_pressed()


        try:
            llm.initialise()
            while True:
                dump = json.dumps(pins.pin_values())
                if comms.connected:
                    await comms.send('lift/status', dump)
                logging.info(f'lift/status: {dump}')
                await asyncio.sleep(3)
        except asyncio.CancelledError:
            logging.warning("Ctrl+C received, exiting.")
            pass
        finally:
            llm.stop()


async def check_io():
    pins = await get_pins()
    print("For this test both doors will be unlocked")
    pins.pinO_lock_door_top.off()
    pins.pinO_lock_door_bottom.off()
    answer = await ainput('Please confirm both doors are unlocked: (Enter "y" or "n"):')
    if answer.lower() not in ('y', 'yes'):
        raise SystemExit('Abandoning --check-io run')

    input_was_activated = False
    def input_fired():
        nonlocal input_was_activated
        input_was_activated = True
    print("Let's check all the inputs")

    inputs = [
        (pins.pinI_estop_top, "EStop top"),
        (pins.pinI_call_pb_top, "Call button top"),
        (pins.pinI_upper_limit, "Upper Limit"),
        (pins.pinI_door_closed_level1, "Door Closed Level 1"),
        (pins.pinI_estop_bottom, "EStop bottom"),
        (pins.pinI_call_pb_bottom, "Call button bottom"),
        (pins.pinI_lower_limit, "Lower Limit"),
        (pins.pinI_door_closed_ground, "Door Closed Ground"),
    ]

    for (pin, message) in inputs:
        pin.falling_edge_callback = input_fired
        print(f'Please activate and then deactivate {message}')
        while not input_was_activated:
            # TODO: It would be nice if the input_fired() interrupted this sleep. Then I 
            # could make the sleep longer, and each time through the loop post a new message so
            # the operator knows the script is still running.
            await asyncio.sleep(0.5)
        pin.falling_edge_callback = None
        input_was_activated = False

    print("We will soon check the motor.")
    while pins.pinI_door_closed_ground() == False:
        print("Please shut the ground door")
        await asyncio.sleep(3.5)
    while pins.pinI_door_closed_level1() == False:
        print("Please shut the level 1 door")
        await asyncio.sleep(3.5)


    answer = ''
    # todo loop for right answer?
    while answer.lower() not in ('u', 'd', 'up', 'down'):
        answer = await ainput('We will move the lift for a short time. Do you want it to move up or down? (Please enter "u" or "d") ')

    motor_check_duration = 4
    direction = 'up' if answer in ['u', 'up'] else 'down'
    print(f"About to move lift {direction}")
    await asyncio.sleep(motor_check_duration)
    if direction == 'up':
        pins.pinO_drive_lift_up.on()
        await asyncio.sleep(motor_check_duration)
        pins.pinO_drive_lift_up.off()
    else:
        pins.pinO_drive_lift_down.on()
        await asyncio.sleep(motor_check_duration)
        pins.pinO_drive_lift_down.off()

    print("Now we will move the lift in the other direction for a short time")
    direction = 'up' if direction == 'down' else 'down'
    print(f"Move lift {direction}")
    await asyncio.sleep(motor_check_duration)
    if direction == 'up':
        pins.pinO_drive_lift_up.on()
        await asyncio.sleep(motor_check_duration)
        pins.pinO_drive_lift_up.off()
    else:
        pins.pinO_drive_lift_down.on()
        await asyncio.sleep(motor_check_duration)
        pins.pinO_drive_lift_down.off()

    print("Testing finished, exiting")
    raise SystemExit()


def main_gpiozero():

    parser = argparse.ArgumentParser(prog='lift control logic')
    parser.add_argument('-d', '--debug', action='store_true')
    parser.add_argument('--safety-timer', action='store_true', default=23)
    parser.add_argument('--check-io', action='store_true', default=False,
        help="""Before starting the logic to drive the lift prompt the user and check each input""")
    parser.add_argument('--mqtt-host', default='localhost')
    args = parser.parse_args()

    if args.debug:
        logging.basicConfig(level=logging.DEBUG)
    else:
        logging.basicConfig(level=logging.INFO)

    if args.check_io:
        asyncio.run(check_io())
        return

    asyncio.run(start(args.safety_timer, args.mqtt_host))
    try:
        pass
    except KeyboardInterrupt:
        pass

if __name__ == '__main__':
    main_gpiozero()