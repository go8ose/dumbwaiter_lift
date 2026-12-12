import argparse
import asyncio
import concurrent.futures

import gpiod



def blocking_io(chip, q, loop):
    # TODO: Make a way for the main thread to tell this thread to stop running.
    # TODO: make a way to pass exceptions/errors back to the main thread
    while True:
        if chip.wait_info_event():
            info_event = chip.read_info_event()
            loop.call_soon_threadsafe(q.put_nowait, info_event)

async def main(argv=None):
    loop = asyncio.get_running_loop()

    parser = argparse.ArgumentParser(
                    prog='simple_edge_button',
                    description='Print a message when a button is pressed')
    parser.add_argument('--chip', default='/dev/gpiochip15')
    parser.add_argument('line')
    args = parser.parse_args(argv)

    chip = gpiod.Chip(args.chip)
    line = gpiod.find_line(args.line)
    lines = chip.get_lines([line.offset()])
    # TODO: send in a config that says I want edge events.
    settings = gpiod.LineSettings(
        direction=gpiod.Direction('OUTPUT'),
        edge_detection=gpiod.line.Edge('FALLING'),
        active_low=False,
        debounce_period=datetime.timedelta(milliseconds=100)
    )
    lines.request(config=settings,consumer='simple_button', type=gpiod.LINE_REQ_DIR_IN, default_vals=[0])
    q = asyncio.Queue()
    with concurrent.futures.ThreadPoolExecutor() as pool:
        await loop.run_in_executor( pool, blocking_io, chip, q, loop)
        while True:
            # q.get() is not threadsafe. But apparently it's fine to call it here in the main thread.
            info_event = await q.get()
            asyncio.run_coroutine_threadsafe(info_event = q.get())

            print(f"{info_event}")

            # TODO: make a way to stop the program. Maybe a signal handler?


    

if __name__ == '__main__':
    asyncio.run(main())
