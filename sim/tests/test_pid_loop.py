from kos_runtime.builtins import PidLoop


def test_pid_loop_moves_toward_setpoint():
    pid = PidLoop(1.0, 0.0, 0.0)
    pid.setPoint = 10.0
    out = pid.update(0.0, 0.0)
    assert out == 10.0
    out2 = pid.update(1.0, 5.0)
    assert out2 == 5.0


def test_pid_loop_respects_output_clamps():
    pid = PidLoop(10.0, 0.0, 0.0)
    pid.setPoint = 100.0
    pid.minOutput = -2.0
    pid.maxOutput = 2.0
    assert pid.update(0.0, 0.0) == 2.0
