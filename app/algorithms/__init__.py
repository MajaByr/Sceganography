from .bpcs import Bpcs
from .edge_adaptive_lsb import EdgeAdaptiveLsb
from .ksx_lsb import KsxLsb
from .lsb_matching_revisited import LsbMatchingRevisited
from .pixel_value_differencing import PixelValueDifferencing
from .reversible_data_hiding import ReversibleDataHiding

ALGORITHMS = (
    LsbMatchingRevisited(),
    ReversibleDataHiding(),
    PixelValueDifferencing(),
    Bpcs(),
    EdgeAdaptiveLsb(),
    KsxLsb(),
)
