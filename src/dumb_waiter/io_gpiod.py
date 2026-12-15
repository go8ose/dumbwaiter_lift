from pathlib import Path
from typing import Callable

import gpiod

from dumb_waiter.io import Input,Output

class OutPin(Output):
    def __init__(self, pin, initial_value=False, active_high=True):
        self.dev = pin

    @property
    def value(self):
        ...

    def on(self):
        ...

    def off(self):
        ...

class InPin(Input):
    def __init__(self, pin, pull_up = False):
        self.dev = pin
        ...

    def __call__(self):
        ...

    @property
    def falling_edge_callback(self):
        ...

    @falling_edge_callback.setter
    def falling_edge_callback(self, value: Callable):
        ... 

    def _falling_call_soon_wrapper(self):
        ...

    @property
    def rising_edge_callback(self):
        ...

    @rising_edge_callback.setter
    def rising_edge_callback(self, value: Callable):
        ...

    def _rising_call_soon_wrapper(self):
        ...

class IO_DUMB_Exception(Exception):
    pass

class NoChipFound(IO_DUMB_Exception):
    pass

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
def find_chip():
    "Look for /dev/gpiochip* devices, and work out which one is likely the GPIO device we want"
    for chip_path in Path('/dev').glob('gpiochip*'):
        with gpiod.Chip(str(chip_path)) as chip:
            chip_info = chip.get_info()
            chip_dict = {}
            chip_names = set()
            for line_num in range(0, chip_info.num_lines):
                chip_dict[line_num] = chip.get_line_info(line_num)
                chip_names.add(chip_dict[line_num].name)

            line_count_found = 0
            for q in lines_wanted:
                if q in chip_names:
                    line_count_found += 1

            if line_count_found > len(lines_wanted)*0.8:
                return str(chip_path)

    raise NoChipFound()

