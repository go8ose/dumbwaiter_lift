import pytest
import asyncio

from .test_fixtures import fake_lift, fake_bottom_lift, fake_top_lift, fake_lift_model

@pytest.mark.asyncio
async def test_unknown_position_move_down(fake_lift):

    fl = await fake_lift
    fl.call(None)
    assert fl.current_state_value == 'lowering'

@pytest.mark.asyncio
async def test_on_bottom_limit_move_up(fake_bottom_lift):
    fl = await fake_bottom_lift
    fl.model.lower_door_closed.var = True
    fl.model.upper_door_closed.var = True
    assert fl.current_state_value == 'stopped_at_bottom'
    fl.call(None)
    assert fl.current_state_value == 'rising'

@pytest.mark.asyncio
async def test_on_top_limit_move_down(fake_top_lift):
    fl = await fake_top_lift
    fl.model.lower_door_closed.var = True
    fl.model.upper_door_closed.var = True
    assert fl.current_state_value == 'stopped_at_top'
    fl.call(None)
    assert fl.current_state_value == 'lowering'

@pytest.mark.asyncio
async def test_safety_timeout_stop(fake_lift):
    fl = await fake_lift
    fl.model.safety_time = 3
    fl.call(None)
    assert fl.current_state_value == 'lowering'
    await asyncio.sleep(1)
    assert fl.current_state_value == 'lowering'
    await asyncio.sleep(2.1)
    assert fl.current_state_value == 'stopped'