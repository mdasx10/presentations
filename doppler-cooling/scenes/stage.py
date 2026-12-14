"""Shared stage geometry for the Doppler-cooling scenes.

All positions are in stage px on the talk's 1920 x 1080 stage (1 Manim unit = 135 px).
The velocity plane is shared by PhotonKicks and Molasses so the two slides stay registered.
"""
import numpy as np
from manim import Text

STAGE_W, STAGE_H = 1920, 1080


def P(x, y):
    """stage px -> manim point (origin at the stage centre)"""
    return np.array([x / 135 - STAGE_W / 270, STAGE_H / 270 - y / 135, 0.0])


def sw(px):
    """manim stroke width for a stroke of `px` stage pixels"""
    return px / 1.35


def R(px):
    """a radius in manim units for `px` stage pixels"""
    return px / 135


# type sizes: CSS px / 1.875 (Fira Sans, measured in the manim skill)
LABEL = dict(font="Fira Sans", font_size=17)   # 32 px labels
SMALL = dict(font="Fira Sans", font_size=15)   # 28 px tick numbers
BIG = dict(font="Fira Sans", font_size=30)     # 56 px readouts


def label(s, color, size=LABEL, **kw):
    return Text(s, color=color, **size, **kw)


# velocity plane (cm/s), zoomed-out view shared by PhotonKicks and Molasses
PLANE_CX, PLANE_CY = 860, 560      # stage px of the view centre
PLANE_S = 1.75                     # px per cm/s
PLANE_HALF_X = 300                 # cm/s shown either side (zoomed out)

VR = 2.94605                       # sodium recoil velocity, cm/s
