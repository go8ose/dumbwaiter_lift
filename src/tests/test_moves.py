import pytest
import asyncio

from .test_fixtures import fake_lift, fake_bottom_lift, fake_top_lift, fake_lift_model

@pytest.mark.asyncio
async def test_unknown_position_move_down(fake_lift):

    fake_lift.call(None)
    assert fake_lift.current_state_value == 'lowering'

@pytest.mark.asyncio
async def test_on_bottom_limit_move_up(fake_bottom_lift):
    fake_bottom_lift.model.lower_door_closed.var = True
    fake_bottom_lift.model.upper_door_closed.var = True
    assert fake_bottom_lift.current_state_value == 'stopped_at_bottom'
    fake_bottom_lift.call(None)
    assert fake_bottom_lift.current_state_value == 'rising'

@pytest.mark.asyncio
async def test_on_top_limit_move_down(fake_top_lift):
    fake_top_lift.model.lower_door_closed.var = True
    fake_top_lift.model.upper_door_closed.var = True
    assert fake_top_lift.current_state_value == 'stopped_at_top'
    fake_top_lift.call(None)
    assert fake_top_lift.current_state_value == 'lowering'

@pytest.mark.asyncio
async def test_safety_timeout_stop(fake_lift):

    fake_lift.model.safety_time = 3
    fake_lift.call(None)
    assert fake_lift.current_state_value == 'lowering'
    await asyncio.sleep(1)
    assert fake_lift.current_state_value == 'lowering'
    await asyncio.sleep(2.1)
    assert fake_lift.current_state_value == 'stopped'