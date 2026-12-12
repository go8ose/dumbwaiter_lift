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
    
    chip = gpiod.Chip(args.chip)
    line = gpiod.find_line(args.line)
    lines = chip.get_lines([line.offset()])
    lines.request(consumer='simple_led_blink', type=gpiod.LINE_REQ_DIR_OUT, default_vals=[0])

    while True:
        lines.set_values([1])
        sleep(args.sleep)
        lines.set_values([0])
        sleep(args.sleep)

if __name__ == '__main__':
    main(sys.argv)