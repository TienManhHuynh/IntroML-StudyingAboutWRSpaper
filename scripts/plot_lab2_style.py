"""Shared Lab 2 matplotlib styling synchronized with Poster A2 V3 typography and palette."""
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
DEFAULT_FONT_DIR = ROOT / 'poster' / 'fonts'

PALETTE = {
    'navy': '#123A61',
    'blue': '#237BC3',
    'teal': '#008577',
    'amber': '#B57716',
    'ink': '#20394D',
    'muted': '#546B7C',
    'grid': '#D4E0E8',
    'neutral': '#99AEBE',
    'crimson': '#B83A3A',
}

METHOD_COLORS = {
    'base': PALETTE['neutral'],
    'baseline': PALETTE['neutral'],
    'wat': PALETTE['teal'],
    'wat-standard': PALETTE['teal'],
    'wat-exponential': PALETTE['navy'],
    'wat-standard-vz': PALETTE['blue'],
    'incremental': PALETTE['blue'],
    'ema': PALETTE['amber'],
    'moving-average': PALETTE['crimson'],
}

METHOD_LABELS = {
    'base': 'Base',
    'baseline': 'Base',
    'wat': 'WAT',
    'wat-standard': 'WAT (Standard)',
    'wat-exponential': 'WAT (Exponential)',
    'wat-standard-vz': 'WAT (Std + VZ)',
    'incremental': 'Incremental-Sum WAT',
    'ema': 'EMA (gamma=0.9)',
    'moving-average': 'Moving Avg (K=64)',
}

_FONT_FILES = {
    'regular': 'BeVietnamPro-Regular.ttf',
    'semibold': 'BeVietnamPro-SemiBold.ttf',
    'bold': 'BeVietnamPro-Bold.ttf',
}
_REGISTERED_FONT_FAMILY = None


def _register_fonts(font_dir=None):
    """Register Be Vietnam Pro TTFs with matplotlib if available; return chosen family."""
    global _REGISTERED_FONT_FAMILY
    from matplotlib import font_manager

    directory = Path(font_dir) if font_dir is not None else DEFAULT_FONT_DIR
    loaded_family = None
    for fname in _FONT_FILES.values():
        fpath = directory / fname
        if fpath.is_file():
            font_manager.fontManager.addfont(str(fpath))
            if loaded_family is None:
                loaded_family = font_manager.FontProperties(fname=str(fpath)).get_name()
    _REGISTERED_FONT_FAMILY = loaded_family or 'DejaVu Sans'
    return _REGISTERED_FONT_FAMILY


def get_font_properties(weight='regular', size=10.5, font_dir=None):
    """Return FontProperties for Be Vietnam Pro weight ('regular', 'semibold', 'bold').

    Parameters: weight name, font size in points, optional font directory override.
    Returns: matplotlib.font_manager.FontProperties falling back to DejaVu Sans.
    """
    from matplotlib.font_manager import FontProperties

    if weight not in _FONT_FILES:
        raise ValueError(f'Unsupported font weight: {weight}')
    directory = Path(font_dir) if font_dir is not None else DEFAULT_FONT_DIR
    fpath = directory / _FONT_FILES[weight]
    if fpath.is_file():
        return FontProperties(fname=str(fpath), size=size)
    return FontProperties(family='DejaVu Sans', weight='bold' if weight == 'bold' else 'normal', size=size)


def apply_lab2_style(font_dir=None, base_size=10.5):
    """Apply consistent Lab 2 matplotlib rcParams matching Poster V3 colors and fonts.

    Parameters: optional font directory path, base font size in points.
    Returns: resolved font family name.
    """
    import matplotlib as mpl

    family = _register_fonts(font_dir)
    mpl.rcParams.update({
        'font.family': 'sans-serif',
        'font.sans-serif': [family, 'DejaVu Sans'],
        'font.size': base_size,
        'axes.edgecolor': PALETTE['muted'],
        'axes.linewidth': 0.9,
        'axes.labelcolor': PALETTE['ink'],
        'axes.titlecolor': PALETTE['navy'],
        'axes.titlesize': base_size + 1.5,
        'axes.titleweight': 'bold',
        'axes.labelsize': base_size,
        'axes.facecolor': 'white',
        'figure.facecolor': 'white',
        'xtick.color': PALETTE['ink'],
        'ytick.color': PALETTE['ink'],
        'xtick.labelsize': base_size - 1.0,
        'ytick.labelsize': base_size - 1.0,
        'legend.frameon': True,
        'legend.facecolor': 'white',
        'legend.edgecolor': PALETTE['grid'],
        'legend.fontsize': base_size - 1.5,
        'grid.color': PALETTE['grid'],
        'grid.linestyle': '-',
        'grid.linewidth': 0.7,
        'savefig.dpi': 300,
        'svg.fonttype': 'none',
    })
    return family


def style_axes(ax, xlabel=None, ylabel=None, title=None, grid_axis='y'):
    """Apply clean spine, grid, and typography styling to a matplotlib Axes.

    Parameters: target Axes, optional xlabel/ylabel/title, grid_axis ('x', 'y', 'both', or None).
    Returns: styled Axes.
    """
    for side in ('top', 'right'):
        ax.spines[side].set_visible(False)
    for side in ('left', 'bottom'):
        ax.spines[side].set_color(PALETTE['muted'])
    if grid_axis is not None:
        ax.grid(True, axis=grid_axis, color=PALETTE['grid'], alpha=0.8, linewidth=0.7)
        ax.set_axisbelow(True)
    if xlabel is not None:
        ax.set_xlabel(xlabel, fontproperties=get_font_properties('semibold', 10.0), color=PALETTE['ink'])
    if ylabel is not None:
        ax.set_ylabel(ylabel, fontproperties=get_font_properties('semibold', 10.0), color=PALETTE['ink'])
    if title is not None:
        ax.set_title(title, fontproperties=get_font_properties('bold', 11.5), color=PALETTE['navy'], pad=8)
    for tick in ax.get_xticklabels() + ax.get_yticklabels():
        tick.set_fontproperties(get_font_properties('regular', 9.0))
    return ax


def save_figure(fig, output_stem, dpi=300):
    """Save figure as both vector SVG and high-resolution PNG (default 300 DPI).

    Parameters: matplotlib Figure, Path or str without extension, output PNG DPI.
    Returns: tuple (svg_path, png_path).
    """
    stem = Path(output_stem)
    stem.parent.mkdir(parents=True, exist_ok=True)
    svg_path = stem.with_suffix('.svg')
    png_path = stem.with_suffix('.png')
    fig.savefig(svg_path, format='svg', bbox_inches='tight')
    fig.savefig(png_path, format='png', dpi=dpi, bbox_inches='tight')
    return svg_path, png_path
