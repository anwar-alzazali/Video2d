import pytest

from video2d.camera import Camera, CameraError


def test_camera_neutral_projection_is_identity():
    camera = Camera(50, 40, 1)
    assert camera.world_to_view(12, 23, 100, 80) == (12, 23)
    assert camera.matrix(100, 80) == (1, 0, 0, 1, 0, 0)


def test_camera_translation_moves_world_point_oppositely():
    camera = Camera(60, 50, 1)
    assert camera.world_to_view(60, 50, 100, 80) == (50, 40)
    assert camera.world_to_view(70, 50, 100, 80) == (60, 40)


def test_camera_zoom_keeps_center_fixed_and_scales_distance():
    camera = Camera(20, 30, 2)
    assert camera.world_to_view(20, 30, 100, 80) == (50, 40)
    assert camera.world_to_view(25, 35, 100, 80) == (60, 50)


@pytest.mark.parametrize("values", [
    (float("nan"), 0, 1), (0, float("inf"), 1), (0, 0, 0), (0, 0, -1),
])
def test_camera_rejects_invalid_values(values):
    with pytest.raises(CameraError):
        Camera(*values)


@pytest.mark.parametrize("size", [(0, 10), (10, 0), (-1, 10), (10.5, 10), (True, 10)])
def test_camera_rejects_invalid_viewport(size):
    with pytest.raises(CameraError):
        Camera(0, 0).matrix(*size)


def test_camera_rejects_non_finite_world_point():
    with pytest.raises(CameraError, match="Titik dunia"):
        Camera(0, 0).world_to_view(float("nan"), 0, 100, 80)
