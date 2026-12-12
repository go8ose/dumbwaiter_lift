from dumb_waiter.io import Input,Output
from dumb_waiter.__main__ import start
import gpiod

class OutPin(Output):
    def __init__(self, pin, initial_value=False, active_high=True):
        self.dev = OutputDevice(pin=pin, initial_value=initial_value, active_high=active_high)

    @property
    def value(self):
        return self.dev.value

    def on(self):
        self.dev.on()

    def off(self):
        self.dev.off()

class InPin(Input):
    def __init__(self, pin, pull_up = False):
        self.dev = Button(pin=pin, bounce_time=0.01, pull_up=pull_up)
        self.main_loop = asyncio.get_running_loop()

    def __call__(self):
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


def main_gpiod():

    parser = argparse.ArgumentParser(prog='lift control logic')
    parser.add_argument('-d', '--debug', action='store_true')
    parser.add_argument('--safety-timer', action='store_true', default=23)
    parser.add_argument('--gpiod-chip', default='/dev/gpiochip15')
    parser.add_argument('--check-io', action='store_true', default=False,
        help="""Before starting the logic to drive the lift prompt the user and check each input""")
    args = parser.parse_args()

    if args.debug:
        logging.basicConfig(level=logging.DEBUG)
    else:
        logging.basicConfig(level=logging.INFO)
    with gpiod.chip(args.gpid_chip) as chip:

        input_offsets = []
        output_offsets = []
        input_lines = chip.get_lines(input_offsets)
        ouput_lines = chip.get_lines(output_offsets)
        input_lines.request(consumer=sys.argv[0], type=gpiod.LINE_REQ_DIR_IN)
        output_lines.request(consumer=sys.argv[0], type=gpiod.LINE_REQ_DIR_OUT)

        asyncio.run(start(args, OutPin, InPin))