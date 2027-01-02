import pytest


from dumb_waiter.io import Input, Output
from dumb_waiter.logic import LiftLogicModel, LiftLogicMachine
from dumb_waiter.comms import Comms

class FakeDigitalInput(Input):
    def __init__(self, initial=False):
        self.var = initial

    def __call__(self):
        return self.var

    
    # I need a wait to change the fake input, hence below methods.
    def toggle(self):
        old_var = self.var
        self.var = not self.var
        if self.falling_edge_callback is not None:
            if old_var == True:
                self.falling_edge_callback()
        if self.rising_edge_callback is not None:
            if old_var == False:
                self.rising_edge_callback()

    def on(self):
        if self.var == True:
            return
        self.var = True
        if self.rising_edge_callback is not None:
            self.rising_edge_callback()

    def off(self):
        if self.var == False:
            return
        self.var = False
        if self.falling_edge_callback is not None:
            self.falling_edge_callback()

class FakeDigitalOutput(Output):
    def __init__(self, name):
        self.name = name
        self.var = False

    @property
    def value(self):
        return self.var

    def on(self):
        self.var = True

    def off(self):
        self.var = False

@pytest.fixture()
def fake_lift_model():
    async def inner_fixture():

        inputs = { 'lower_limit': FakeDigitalInput(), 'upper_limit': FakeDigitalInput(), 'estop1': FakeDigitalInput(), 'estop2': FakeDigitalInput(), 'upper_door_closed': FakeDigitalInput(),
            'lower_door_closed': FakeDigitalInput(),
        }
        outputs = {
            'raise': FakeDigitalOutput('raise'),
            'lower': FakeDigitalOutput('lower'),
            'lock_door_top': FakeDigitalOutput('lock_door_top'),
            'lock_door_bottom': FakeDigitalOutput('lock_door_bottom'),
        }

        model=LiftLogicModel(
            estop1=inputs['estop1'], 
            estop2=inputs['estop2'], 
            lower_limit=inputs['lower_limit'], 
            upper_limit=inputs['upper_limit'], 
            upper_door_closed=inputs['upper_door_closed'], 
            lower_door_closed=inputs['lower_door_closed'],
            raise_lift=outputs['raise'],
            lower_lift=outputs['lower'],
            lock_door_top=outputs['lock_door_top'],
            lock_door_bottom=outputs['lock_door_bottom'],
            safety_time=5,
            comms=Comms('localhost')
            )

        return model
    return inner_fixture()

@pytest.fixture()
def fake_lift(fake_lift_model):
    async def inner_fixture():
        flm = await fake_lift_model
        llm = LiftLogicMachine(flm)
        flm.estop1.rising_edge_callback = llm.estop_pressed
        flm.estop2.rising_edge_callback = llm.estop_pressed
        flm.lower_limit.rising_edge_callback = lambda: llm.stop_lowering()
        flm.upper_limit.rising_edge_callback = lambda: llm.stop_rising()
        flm.upper_door_closed.falling_edge_callback = lambda: llm.door_opens()
        flm.lower_door_closed.falling_edge_callback = lambda: llm.door_opens()
        flm.upper_door_closed.on()
        flm.lower_door_closed.on()
        llm.initialise()
        return llm
    return inner_fixture()

@pytest.fixture()
def fake_bottom_lift(fake_lift_model):
    '''A fake lift that starts with the lower_limit true, or activated. i.e. the lift is on that limit'''
    async def inner_fixture():
        flm = await fake_lift_model
        flm.lower_limit.var = True
        llm = LiftLogicMachine(flm)
        flm.estop1.rising_edge_callback = llm.estop_pressed
        flm.estop2.rising_edge_callback = llm.estop_pressed
        flm.lower_limit.rising_edge_callback = lambda: llm.stop_lowering()
        flm.upper_limit.rising_edge_callback = lambda: llm.stop_rising()
        flm.upper_door_closed.falling_edge_callback = lambda: llm.door_opens()
        flm.lower_door_closed.falling_edge_callback = lambda: llm.door_opens()
        flm.upper_door_closed.on()
        flm.lower_door_closed.on()
        llm.initialise()
        return llm
    return inner_fixture()

@pytest.fixture()
def fake_top_lift(fake_lift_model):
    '''A fake lift that starts with the upper_limit true, or activated. i.e. the lift is on that limit'''
    async def inner_fixture():
        flm = await fake_lift_model
        flm.upper_limit.var = True
        llm = LiftLogicMachine(flm)
        flm.estop1.rising_edge_callback = llm.estop_pressed
        flm.estop2.rising_edge_callback = llm.estop_pressed
        flm.lower_limit.rising_edge_callback = lambda: llm.stop_lowering()
        flm.upper_limit.rising_edge_callback = lambda: llm.stop_rising()
        flm.upper_door_closed.falling_edge_callback = lambda: llm.door_opens()
        flm.lower_door_closed.falling_edge_callback = lambda: llm.door_opens()
        flm.upper_door_closed.on()
        flm.lower_door_closed.on()
        llm.initialise()
        return llm

    return inner_fixture()
