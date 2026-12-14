import os

from PySide6.QtWidgets import QStyle
from PySide6.QtCore import QEasingCurve, QPointF


def fluid_easing() -> QEasingCurve:
    """PathInterpolator(0.2f, 0f, 0f, 1f) used across the Android app.

    Shared by the taskbar, filter bar and settings screen transitions.
    """
    curve = QEasingCurve(QEasingCurve.Type.BezierSpline)
    curve.addCubicBezierSegment(QPointF(0.2, 0.0), QPointF(0.0, 1.0), QPointF(1.0, 1.0))
    return curve


def spatial_easing() -> QEasingCurve:
    """Short, lightly underdamped travel for small controls, not opacity."""
    curve = QEasingCurve(QEasingCurve.Type.OutBack)
    curve.setOvershoot(0.95)
    return curve


def motion_enabled(widget) -> bool:
    # Honor the platform style hint and an explicit reduced-motion override.
    if os.getenv("SOCKSICLE_REDUCE_MOTION", "").casefold() in {"1", "true", "yes"}:
        return False
    return widget.style().styleHint(QStyle.StyleHint.SH_Widget_Animation_Duration, None, widget) > 0
