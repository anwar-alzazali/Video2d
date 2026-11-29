import pytest

from video2d.environment.surfaces import (
    EnvironmentSurface,
    find_support_target,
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


def test_find_support_target_selects_nearest_compatible_segment_below_foot():
    floor = resolve_environment_surface(EnvironmentSurface.from_dict({
        "id": "lantai",
        "start": {"x": 0, "y": 100},
        "end": {"x": 200, "y": 100},
    }), (1, 0, 0, 1, 0, 0))
    platform = resolve_environment_surface(EnvironmentSurface.from_dict({
        "id": "platform",
        "start": {"x": 40, "y": 80},
        "end": {"x": 120, "y": 80},
    }), (1, 0, 0, 1, 0, 0))
    wall = resolve_environment_surface(EnvironmentSurface.from_dict({
        "id": "wall",
        "start": {"x": 50, "y": 60},
        "end": {"x": 50, "y": 120},
        "tags": ["obstacle"],
        "compatibility": ["wall"],
    }), (1, 0, 0, 1, 0, 0))

    result = find_support_target(
        (80, 70), [floor, platform, wall], max_distance=40
    )

    assert result is not None
    assert result.surface_id == "platform"
    assert result.position == pytest.approx((80, 80))
    assert result.distance == pytest.approx(10)


def test_find_support_target_rejects_surface_above_out_of_range_or_outside_x():
    above = resolve_environment_surface(EnvironmentSurface.from_dict({
        "id": "atas",
        "start": {"x": 0, "y": 40},
        "end": {"x": 100, "y": 40},
    }), (1, 0, 0, 1, 0, 0))
    far = resolve_environment_surface(EnvironmentSurface.from_dict({
        "id": "jauh",
        "start": {"x": 0, "y": 200},
        "end": {"x": 100, "y": 200},
    }), (1, 0, 0, 1, 0, 0))
    off_x = resolve_environment_surface(EnvironmentSurface.from_dict({
        "id": "samping",
        "start": {"x": 120, "y": 90},
        "end": {"x": 160, "y": 90},
    }), (1, 0, 0, 1, 0, 0))

    assert find_support_target((50, 60), [above, far, off_x], max_distance=30) is None


def test_find_support_target_validates_query():
    with pytest.raises(SurfaceError, match="non-negatif"):
        find_support_target((1, 2), [], max_distance=-1)
