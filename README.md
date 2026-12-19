This is an experiment. It's meant to be a python project to control a small lift
that only has two levels, and ground level and a first level.

Currently this project is setup to use uv to manage dependencies. 

To use this software you should: (this is an aspirational series of steps, they haven't been tested yet)
 0. setup your raspberry pi so you have console access to it, python is installed, and pip-tools is installed.
 1. Install uv, see https://docs.astral.sh/uv/
 2. clone the repo to your raspberry pi, preferably into ~/dumbwaiter_lift
 3. Option A: Use UV to Install everything
    1. Install the system dependencies the software will need to build. Run `sudo apt install python3-dev liblgpio-dev swig`
    1. Change into the directory for the git clone, i.e. run: cd ~/dumbwaiter_lift
    1. Run: `uv sync`
 4. Option B: Use UV to Install python and dependencies, using system installed software.
    1. Install the system dependencies the software will need. Run `sudo apt install python3-gpiozero python3-lgpio`
    1. Change into the directory for the git clone, i.e. run: cd ~/dumbwaiter_lift
    1. Create a virtual environment that can use the system install lgpio libraries. Run `uv venv --python /usr/bin/python3 --system-site-packages`
    1. Activate the virtual environment. Run `source .venv/bin/activate`
    1. .... something to install the dumbwaiter_lift software into the virtual environment.
 4. run the lift software 
   1. If you did option A run: uv run dumbwaiter_lift
   1. If you did option B run: dumbwaiter_lift


Once you are happy with it working you could copy the systemd-user.service file to ~/.config/systemd/user/dumb-waiter.service, and then run 'systemctl --user start dumb-waiter.service'.
After you have don that run `journalctl --user -u dumb-waiter.service -f` to see the log output from the script.

If you are developing on this software
 * To update the dependencies run: `uv sync --dev`
 * To run the code directly run: `uv run dumbwaiter_lift`
