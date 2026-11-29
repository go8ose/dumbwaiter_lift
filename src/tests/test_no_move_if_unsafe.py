import pytest

from .test_fixtures import fake_lift, fake_lift_model

@pytest.mark.asyncio
async def test_unknown_position_move_down(fake_lift):

    # Initially stopped
    assert fake_lift.current_state_value == 'stopped'
    
    # Check if upper door is open, the lift doesn't move
    fake_lift.model.upper_door_closed.off()
    fake_lift.call(None)
    assert fake_lift.current_state_value == 'stopped'

    # Check if lower door is open, the lift doesn't move
    fake_lift.model.upper_door_closed.on()
    fake_lift.model.lower_door_closed.off()
    fake_lift.call(None)
    assert fake_lift.current_state_value == 'stopped'
    
    # Check if both doors are open the lift doesn't move
    fake_lift.model.upper_door_closed.off()
    fake_lift.model.lower_door_closed.off()
    fake_lift.call(None)
    assert fake_lift.current_state_value == 'stopped'

    # Check if the lift will move if we close both doors and call it
    fake_lift.model.upper_door_closed.on()
    fake_lift.model.lower_door_closed.on()
    fake_lift.call(None)
    assert fake_lift.current_state_value == 'lowering'



if __name__ == '__main__':
    unittest.main()
