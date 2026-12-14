import sys
import argparse
from time import sleep

import gpiod

def main(argv=None):
    parser = argparse.ArgumentParser(
                    prog='simple_led_blink',
                    description='Makes a LED blink on a raspberry PI (turns a gpio pin on and off)',)
    parser.add_argument('--chip', default='/dev/gpiochip15')
    parser.add_argument('--sleep', type=int, default=1)
    parser.add_argument('line')
    args = parser.parse_args(argv)
    
    with gpiod.Chip(args.chip) as chip:
        config = {
            args.line: gpiod.LineSettings(direction = gpiod.line.Direction.OUTPUT)
        }
        lines = chip.request_lines(config=config, consumer='simple_led_blink')
        breakpoint()

        while True:
            lines.set_value(args.line, gpiod.line.Value.ACTIVE)
            sleep(args.sleep)
            lines.set_value(args.line, gpiod.line.Value.INACTIVE)
            sleep(args.sleep)

if __name__ == '__main__':
    main(sys.argv)
