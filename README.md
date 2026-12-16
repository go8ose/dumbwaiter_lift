This is an experiment. It's meant to be a python project to control a small lift
that only has two levels, and ground level and a first level.

Currently this project is setup to use uv to manage dependencies. 

To use this software you should: (this is an aspirational series of steps, they haven't been tested yet)
 0. setup your raspberry pi so you have console access to it, python is installed, and pip-tools is installed.
 1. Install uv, see https://docs.astral.sh/uv/
 2. clone the repo to your raspberry pi, preferably into ~/dumbwaiter_lift
 3. Use UV to Install python and dependencies
    1. Install the system dependencies uv will need to install lgpio. Run `sudo apt install swig python3-dev`
    1. Change into the directory for the git clone, i.e. run: cd ~/dumbwaiter_lift
    1. Run: uv sync
 4. run the lift software by running: uv run dumbwaiter_lift

Once you are happy with it working you could copy the systemd-user.service file to ~/.config/systemd/user/dumb-waiter.service, and then run 'systemctl --user start dumb-waiter.service'.
After you have don that run `journalctl --user -u dumb-waiter.service -f` to see the log output from the script.

If you are developing on this software you should run: uv sync --dev
