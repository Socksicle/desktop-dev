"""QR overlay rendering tests."""
import builtins

from ui.qr_overlay_dialog import _qr_image


def test_qr_image_renders_without_imageqt(monkeypatch):
    real_import = builtins.__import__

    def guarded_import(name, *args, **kwargs):
        if name == "PIL.ImageQt":
            raise AssertionError("QR rendering must not import PIL.ImageQt")
        return real_import(name, *args, **kwargs)

    monkeypatch.setattr(builtins, "__import__", guarded_import)

    image = _qr_image("ss://example")

    assert not image.isNull()
    assert image.width() == image.height() > 0
    colors = {
        image.pixelColor(x, y).name()
        for y in range(image.height())
        for x in range(image.width())
    }
    assert colors == {"#000000", "#ffffff"}
