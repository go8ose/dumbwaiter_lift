import pytest

from .test_fixtures import fake_lift, fake_lift_model

@pytest.mark.asyncio
async def test_unknown_position_move_down(fake_lift):
    fl = await fake_lift
    # Initially stopped
    assert fl.current_state_value == 'stopped'
    
    # Check if upper door is open, the lift doesn't move
    fl.model.upper_door_closed.off()
    fl.call(None)
    assert fl.current_state_value == 'stopped'

    # Check if lower door is open, the lift doesn't move
    fl.model.upper_door_closed.on()
    fl.model.lower_door_closed.off()
    fl.call(None)
    assert fl.current_state_value == 'stopped'
    
    # Check if both doors are open the lift doesn't move
    fl.model.upper_door_closed.off()
    fl.model.lower_door_closed.off()
    fl.call(None)
    assert fl.current_state_value == 'stopped'

    # Check if the lift will move if we close both doors and call it
    fl.model.upper_door_closed.on()
    fl.model.lower_door_closed.on()
    fl.call(None)
    assert fl.current_state_value == 'lowering'