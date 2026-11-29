import pytest

from video2d.particles import ParticleEmitter, ParticleError


def _emitter(seed=42):
    return ParticleEmitter.from_dict({
        "id": "debu",
        "seed": seed,
        "count": 20,
        "x": 10,
        "y": 20,
        "velocity_x_min": -1,
        "velocity_x_max": 1,
        "velocity_y_min": 0.5,
        "velocity_y_max": 2,
        "lifetime_frames": 30,
        "radius": 2,
        "color": "#ffffff",
    })


def test_same_seed_and_absolute_frame_produce_identical_particles():
    emitter = _emitter()
    first = emitter.evaluate(12)
    emitter.evaluate(2)
    emitter.evaluate(25)
    second = emitter.evaluate(12)
    assert first == second


def test_different_seeds_produce_controlled_variation():
    assert _emitter(42).evaluate(12) != _emitter(43).evaluate(12)


def test_particles_expire_at_lifetime_boundary():
    emitter = _emitter()
    assert len(emitter.evaluate(0)) == 20
    assert len(emitter.evaluate(29)) == 20
    assert emitter.evaluate(30) == ()


@pytest.mark.parametrize("values", [
    {"seed": True},
    {"count": 0},
    {"count": 1001},
    {"lifetime_frames": 0},
    {"velocity_x_min": 2, "velocity_x_max": 1},
    {"x": float("nan")},
    {"radius": 0},
    {"color": "red"},
])
def test_emitter_rejects_invalid_parameters(values):
    data = {
        "id": "debu", "seed": 1, "count": 10,
        "lifetime_frames": 20, "velocity_x_min": 0,
        "velocity_x_max": 1, "velocity_y_min": 0,
        "velocity_y_max": 1,
    }
    data.update(values)
    with pytest.raises(ParticleError):
        ParticleEmitter.from_dict(data)


def test_particle_evaluation_rejects_non_integer_or_negative_frame():
    emitter = _emitter()
    with pytest.raises(ParticleError):
        emitter.evaluate(-1)
    with pytest.raises(ParticleError):
        emitter.evaluate(1.5)
