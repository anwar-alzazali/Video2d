import pytest

from video2d.environment.surfaces import (
    EnvironmentSurface,
    SurfaceError,
    resolve_environment_surface,
)


def test_surface_resolves_to_world_and_interpolates_height():
    surface = EnvironmentSurface.from_dict({
        "id": "tanah",
        "start": {"x": 0, "y": 10},
        "end": {"x": 100, "y": 30},
    })
    resolved = resolve_environment_surface(
        surface, (2, 0, 0, 2, 10, 5)
    )

    assert resolved.start == pytest.approx((10, 25))
    assert resolved.end == pytest.approx((210, 65))
    assert resolved.height_at(110) == pytest.approx(45)
    assert resolved.height_at(9) is None
    assert resolved.compatibility == ("support",)


def test_surface_handles_reversed_direction_and_vertical_segment():
    reversed_surface = EnvironmentSurface.from_dict({
        "id": "miring",
        "start": {"x": 100, "y": 30},
        "end": {"x": 0, "y": 10},
    })
    resolved = resolve_environment_surface(
        reversed_surface, (1, 0, 0, 1, 0, 0)
    )
    assert resolved.height_at(50) == pytest.approx(20)

    vertical = EnvironmentSurface.from_dict({
        "id": "dinding",
        "start": {"x": 5, "y": 0},
        "end": {"x": 5, "y": 100},
    })
    vertical_world = resolve_environment_surface(
        vertical, (1, 0, 0, 1, 0, 0)
    )
    assert vertical_world.height_at(5) is None


@pytest.mark.parametrize("values", [
    {"id": "", "start": {"x": 0, "y": 0}, "end": {"x": 1, "y": 1}},
    {"id": "nol", "start": {"x": 1, "y": 1}, "end": {"x": 1, "y": 1}},
    {"id": "nan", "start": {"x": float("nan"), "y": 0}, "end": {"x": 1, "y": 1}},
    {"id": "tag", "start": {"x": 0, "y": 0}, "end": {"x": 1, "y": 1}, "tags": [""]},
])
def test_invalid_surface_definition_is_rejected(values):
    with pytest.raises(SurfaceError):
        EnvironmentSurface.from_dict(values)


def test_singular_or_non_finite_world_matrix_is_rejected():
    surface = EnvironmentSurface.from_dict({
        "id": "lantai",
        "start": {"x": 0, "y": 0},
        "end": {"x": 10, "y": 0},
    })
    with pytest.raises(SurfaceError, match="singular"):
        resolve_environment_surface(surface, (1, 0, 2, 0, 0, 0))
    with pytest.raises(SurfaceError, match="finite"):
        resolve_environment_surface(surface, (1, 0, 0, 1, float("nan"), 0))

