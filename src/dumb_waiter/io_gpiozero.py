import re
from typing import Callable
from pathlib import Path
from functools import cache
import logging
import asyncio

from gpiozero import DigitalInputDevice, OutputDevice, Button
import lgpio
from gpiozero.pins.lgpio import LGPIOFactory

from dumb_waiter.io import Input,Output


logger = logging.getLogger(__name__)

lines_wanted = (
    'GPIO2',
    'GPIO3',
    'GPIO4',
    'GPIO5',
    'GPIO6',
    'GPIO7',
    'GPIO8',
    'GPIO9',
    'GPIO10',
    'GPIO11',
    'GPIO12',
    'GPIO13',
    'GPIO14',
    'GPIO15',
    'GPIO16',
    'GPIO17',
    'GPIO18',
    'GPIO19',
    'GPIO20',
    'GPIO21',
    'GPIO22',
    'GPIO23',
    'GPIO24',
    'GPIO25',
    'GPIO26',
)

@cache
def find_chip():
    "Look for /dev/gpiochip* devices, and work out which one is likely the GPIO device we want"
    end_digits_re = re.compile(r'.*?([0-9]+)$')
    for chip_path in Path('/dev').glob('gpiochip*'):
        if chip_path.is_symlink():
            continue

        chip_number = int(end_digits_re.match(str(chip_path)).group(1))
        logger.debug(f"{chip_path} {chip_number}")
        chip_handle = lgpio.gpiochip_open(chip_number)
        if chip_handle < 0:
            continue
        try:
            chip_info_result = lgpio.gpio_get_chip_info(chip_handle)
            if isinstance(chip_info_result, int) and chip_info_result < 0:
                # I could log the failure code... but the code just wants to
                # find the right chip, so let's not care about why this failed.
                continue
            chip_ok_status, number_of_lines, chip_name, chip_label = chip_info_result
            logger.debug(f'{chip_name} {chip_label} has {number_of_lines} lines')
            logger.debug('-----')
            wanted_line_count = 0
            for line_number in range(0,number_of_lines):
                line_info_result = lgpio.gpio_get_line_info(chip_handle, line_number)
                if isinstance(line_info_result, int) and line_info_result < 0:
                    # I could log the failure code... but the code just wants to
                    # find the right chip, so let's not care about why this failed.
                    continue
                line_okay_status, GPIO_number, line_flags, line_name, line_user = line_info_result
                if line_name in lines_wanted:
                    wanted_line_count += 1
                logger.debug(f'{line_name} line_user:{line_user}')

            if wanted_line_count > len(lines_wanted) * 0.8:
                return chip_number

        finally:
            lgpio.gpiochip_close(chip_handle)

class OutPin(Output):
    def __init__(self, name, pin, initial_value=False, active_high=True):
        factory = LGPIOFactory(chip=find_chip())
        self.dev = OutputDevice(pin=pin, initial_value=initial_value, active_high=active_high, pin_factory=factory)
        self.name = name

    @property
    def value(self):
        return self.dev.value

    def on(self):
        self.dev.on()

    def off(self):
        self.dev.off()

class InPin(Input):
    def __init__(self, name, pin, pull_up = False):
        factory = LGPIOFactory(chip=find_chip())
        self.dev = Button(pin=pin, bounce_time=0.01, pull_up=pull_up, pin_factory=factory)
        self.main_loop = asyncio.get_running_loop()
        self.name = name

    def __call__(self):
        return self.dev.value

    @property
    def value(self):
        return self.dev.value

    @property
    def falling_edge_callback(self):
        return self.dev.when_deactivated

    @falling_edge_callback.setter
    def falling_edge_callback(self, value: Callable):
        
        # If the callback is set, we need to store it somewhere, and then setup the gpio device
        # to fire a callback when the event occurs. But gpio creates a new thread which executes 
        # the callback. I want the callback to occur in the main thread.
        self.callable_to_fire_on_falling_edge = value
        self.dev.when_deactivated = self._falling_call_soon_wrapper

    def _falling_call_soon_wrapper(self):
        self.main_loop.call_soon_threadsafe(self.callable_to_fire_on_falling_edge)

    @property
    def rising_edge_callback(self):
        return self.dev.when_activated

    @rising_edge_callback.setter
    def rising_edge_callback(self, value: Callable):
        
        # If the callback is set, we need to store it somewhere, and then setup the gpio device
        # to fire a callback when the event occurs. But gpio creates a new thread which executes 
        # the callback. I want the callback to occur in the main thread.
        self.callable_to_fire_on_rising_edge = value
        self.dev.when_activated = self._rising_call_soon_wrapper

    def _rising_call_soon_wrapper(self):
        self.main_loop.call_soon_threadsafe(self.callable_to_fire_on_rising_edge)
