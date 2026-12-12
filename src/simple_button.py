import sys
import argparse
from time import sleep
import asyncio

import gpiod

async def run(lines):
    values = lines.get_values()
    print(f"{values}")
    while True:
        await asyncio.sleep(1)
        new_values = lines.get_values()
        if new_values != values:
            print(f"{values}")
        values = new_values


def main(argv=None):
    parser = argparse.ArgumentParser(
                    prog='simple_button',
                    description='repeatedly prints the value of an input, when it changes',)
    parser.add_argument('--chip', default='/dev/gpiochip15')
    parser.add_argument('line')
    args = parser.parse_args(argv)
    
    chip = gpiod.Chip(args.chip)
    line = gpiod.find_line(args.line)
    lines = chip.get_lines([line.offset()])
    lines.request(consumer='simple_button', type=gpiod.LINE_REQ_DIR_IN, default_vals=[0])

    asyncio.run(run(lines))


if __name__ == '__main__':
    main(sys.argv)
