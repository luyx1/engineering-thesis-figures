"""Portable utilities. Never change scientific data. Python >=3.9; Matplotlib >=3.6 recommended."""
from pathlib import Path
import warnings
import logging
import math
import matplotlib as mpl
from matplotlib import pyplot as plt, font_manager
from matplotlib.ft2font import FT2Font

ROOT = Path(__file__).resolve().parents[1]
STYLE = ROOT / "assets" / "engineering-thesis.mplstyle"
CJK = ("Noto Serif CJK SC", "Source Han Serif SC", "Songti SC", "SimSun",
       "NSimSun", "Noto Sans CJK SC", "Source Han Sans SC", "Microsoft YaHei",
       "PingFang SC", "AR PL UMing CN", "WenQuanYi Zen Hei")
WESTERN = ("Times New Roman", "Liberation Serif", "DejaVu Serif")
BLUE, ORANGE, GREEN, GRAY, INK = "#2878B5", "#B76A32", "#4C8052", "#68747D", "#30353A"

def choose_font(candidates, required_text=""):
    """Return actual family/path with required glyphs; do not silently claim fallback is requested font."""
    chars = {ord(c) for c in required_text if not c.isspace()}
    for family in candidates:
        try:
            path = font_manager.findfont(font_manager.FontProperties(family=[family]), fallback_to_default=False)
            cmap = FT2Font(path).get_charmap()
            if chars.issubset(cmap):
                return family, str(path)
        except (ValueError, RuntimeError, OSError):
            continue
    raise RuntimeError("No installed candidate font covers required text: " + repr(required_text))

def setup_style(chinese_text="", western=None, chinese=None):
    """Load style and return actual font tuples.

    Pass nonempty chinese_text containing the actual required Chinese glyphs
    for Chinese figures. Only then is fonts["chinese"] populated; it is
    absent for setup_style(chinese_text="").

    For a Text mixing Chinese and MathText ($...$), set its fontfamily
    explicitly to fonts["chinese"][0]. The default Western-first family
    fallback may work for plain CJK but fail in MathText's regular segment.
    Pure mathematical/Latin labels can keep the Western family.
    For exact independent fonts, use separate text objects.
    """
    if not STYLE.is_file():
        raise FileNotFoundError(STYLE)
    plt.style.use(STYLE)
    west = choose_font((western,) if western else WESTERN, "A0−")
    families = [west[0]]
    selected = {"western": west}
    if chinese_text:
        cjk = choose_font((chinese,) if chinese else CJK, chinese_text)
        families.append(cjk[0])
        selected["chinese"] = cjk
    mpl.rcParams["font.family"] = families
    return selected

def make_figure(width_mm=165, height_mm=90, **kwargs):
    if not all(math.isfinite(v) and v > 0 for v in (width_mm,height_mm)):
        raise ValueError("Figure dimensions must be positive finite millimetres")
    return plt.figure(figsize=(width_mm/25.4,height_mm/25.4), layout="constrained", **kwargs)

def check_size(path, width_mm, height_mm, dpi=300):
    """Check physical dimensions using PyMuPDF or Pillow when available; report not checked if missing."""
    path = Path(path)
    ext = path.suffix.lower()
    if ext == ".pdf":
        try:
            import fitz
        except ImportError:
            return {"checked": False, "reason": "PyMuPDF unavailable"}
        with fitz.open(path) as doc:
            r = doc[0].rect
            actual = (r.width*25.4/72, r.height*25.4/72)
        if max(abs(a-b) for a,b in zip(actual,(width_mm,height_mm))) > 0.1:
            raise ValueError(f"PDF size {actual} != requested {(width_mm,height_mm)}")
        return {"checked": True, "mm": actual}
    if ext == ".png":
        try:
            from PIL import Image
        except ImportError:
            return {"checked": False, "reason": "Pillow unavailable"}
        with Image.open(path) as im:
            actual = im.size
        expected = (width_mm/25.4*dpi,height_mm/25.4*dpi)
        if max(abs(a-b) for a,b in zip(actual,expected)) > 1.1:
            raise ValueError(f"PNG size {actual} != expected {expected}")
        return {"checked": True, "px": actual}
    if ext == ".svg":
        import xml.etree.ElementTree as ET
        root = ET.parse(path).getroot()
        def mm(s):
            if s.endswith("pt"): return float(s[:-2])*25.4/72
            if s.endswith("mm"): return float(s[:-2])
            raise ValueError("Unknown SVG dimension: "+s)
        actual=(mm(root.attrib["width"]),mm(root.attrib["height"]))
        if max(abs(a-b) for a,b in zip(actual,(width_mm,height_mm)))>0.1:
            raise ValueError(f"SVG size {actual} != requested {(width_mm,height_mm)}")
        return {"checked":True,"mm":actual}
    return {"checked":False,"reason":"unsupported check format"}

def export_figure(fig, path, *, dpi=300, svg_text=True, overwrite=False,
                  layout_pairs=(), layout_containers=(), diagnostics=(), annotation_axes=()):
    """Exact-size export with real text bounds and missing-glyph checks.

    layout_pairs: iterable of (artist1, artist2) pairs to keep separate.
    layout_containers: iterable of (text_artist, containing_patch) pairs.
    Do not pass (axis, axis, direction) triples from check_panel_separation.
    annotation_axes: axes for automatic engineering text/title/spine checks.
    Use check_annotation_clearance separately with selected physical edges.
    When annotation_axes is nonempty, figure-level text must occupy independent
    external space; its clearance is checked by check_figure_notes.
    diagnostics: previously collected geometry/layout issue strings; nonempty
    diagnostics reject export before touching any output file.
    This gate does not replace scientific/visual review.
    """
    issues = list(diagnostics)
    if issues:
        raise RuntimeError("Geometry/layout did not pass: " + "; ".join(map(str, issues)))
    from tempfile import NamedTemporaryFile
    path = Path(path)
    if path.exists() and not overwrite:
        raise FileExistsError(path)
    path.parent.mkdir(parents=True,exist_ok=True)
    w,h = (float(v)*25.4 for v in fig.get_size_inches())
    old_dpi=fig.dpi
    log_records=[]
    class GlyphHandler(logging.Handler):
        def emit(self, record):
            msg=record.getMessage()
            if "glyph" in msg.lower() and ("does not have" in msg.lower() or "missing" in msg.lower() or "substituting" in msg.lower()):
                log_records.append(msg)
    logger=logging.getLogger("matplotlib")
    handler=GlyphHandler()
    logger.addHandler(handler)
    temp=None
    try:
        with mpl.rc_context({"savefig.bbox":None,"svg.fonttype":"none" if svg_text else "path"}):
            with warnings.catch_warnings(record=True) as seen:
                warnings.simplefilter("always")
                fig.set_dpi(dpi)
                issues=check_text_layout(fig,pairs=layout_pairs,containers=layout_containers)
                issues.extend(_dimension_layout_issues(fig))
                annotation_axes=tuple(annotation_axes)
                for ax in annotation_axes:
                    issues.extend(check_annotation_clearance(ax))
                if annotation_axes:
                    issues.extend(check_figure_notes(fig))
                if issues:
                    raise RuntimeError("Layout did not pass: "+"; ".join(issues))
                with NamedTemporaryFile(dir=path.parent,suffix=path.suffix,delete=False) as f:
                    temp=Path(f.name)
                fig.savefig(temp,dpi=dpi,bbox_inches=None)
            problems=[str(x.message) for x in seen if "glyph" in str(x.message).lower() or "layout not applied" in str(x.message).lower()]
            if problems or log_records:
                raise RuntimeError("; ".join(dict.fromkeys(problems+log_records)))
        result=check_size(temp,w,h,dpi)
        temp.replace(path)
        return result
    finally:
        logger.removeHandler(handler)
        fig.set_dpi(old_dpi)
        if temp is not None:
            temp.unlink(missing_ok=True)


def check_text_layout(fig, *, artists=None, pairs=(), containers=(), padding_mm=2.0):
    """Inspect renderer geometry; return problems, not a blanket scientific/visual pass.

    artists: optional text/legend artists to check against the canvas (default all visible text).
    pairs: explicit pairs of artists that must not overlap.
    containers: (text_artist, containing_patch) tuples for workflow labels.
    padding_mm: inner padding for node text; choose by the final physical figure size.
    """
    from matplotlib.text import Text
    fig.canvas.draw()
    renderer = fig.canvas.get_renderer()
    canvas = fig.bbox
    padding = padding_mm * fig.dpi / 25.4
    problems = []
    if artists is None:
        from matplotlib.legend import Legend
        # Locators can allocate visible=True tick labels outside the view.
        # Axis.draw does not render those labels; ignore them, not real overflow.
        excluded = set()
        for ax in fig.axes:
            axes_to_check = [ax.xaxis, ax.yaxis]
            zaxis = getattr(ax, "zaxis", None)
            if zaxis is not None:
                axes_to_check.append(zaxis)
            # Axes3D draws only ticks within each 3D axis's view interval.
            # Its set_axis_off state is stored separately from 2D axison.
            axis_on = getattr(ax, "_axis3don", ax.axison) if zaxis is not None else ax.axison
            for axis in axes_to_check:
                lo, hi = sorted(axis.get_view_interval())
                tol = max(abs(hi-lo)*1e-10, 1e-12)
                hidden = not (ax.get_visible() and axis_on and axis.get_visible())
                if hidden:
                    excluded.update((id(axis.label), id(axis.offsetText)))
                for tick in axis.get_major_ticks() + axis.get_minor_ticks():
                    loc = tick.get_loc()
                    if hidden or not tick.get_visible() or not (lo-tol <= loc <= hi+tol):
                        excluded.update((id(tick.label1), id(tick.label2)))
        artists = [a for a in fig.findobj(Text)
                   if a.get_visible() and a.get_text().strip() and id(a) not in excluded]
        artists += [a for a in fig.findobj(Legend) if a.get_visible()]
    def extent(a):
        return a.get_window_extent(renderer)
    def ident(a):
        return a.get_text() if isinstance(a, Text) else type(a).__name__
    def outside(a,b,pad=0):
        return (a.x0 < b.x0+pad-0.5 or a.x1 > b.x1-pad+0.5 or
                a.y0 < b.y0+pad-0.5 or a.y1 > b.y1-pad+0.5)
    for a in artists:
        if a.get_visible() and outside(extent(a),canvas):
            problems.append(f"Outside canvas: {ident(a)}")
    for a,b in pairs:
        if a.get_visible() and b.get_visible() and extent(a).overlaps(extent(b)):
            problems.append(f"Overlap: {ident(a)} / {ident(b)}")
    for a,b in containers:
        if a.get_visible() and b.get_visible() and outside(extent(a),extent(b),padding):
            problems.append(f"Insufficient node padding: {ident(a)}")
    return problems


def fit_layout(build, adjust, inspect=None, *, max_attempts=5):
    """Build -> inspect -> adjust. Return only a figure with no reported issues.

    build(attempt) constructs a figure from the caller's current layout state.
    adjust(issues, attempt) updates that state, preferably only affected elements.
    inspect(fig) returns a list of layout issues; defaults to check_text_layout.
    No saving occurs here. Failure closes rejected figures and raises RuntimeError.
    This is a geometric gate, not a scientific or aesthetic verdict.
    """
    if not isinstance(max_attempts, int) or max_attempts < 1:
        raise ValueError("max_attempts must be a positive integer")
    inspect = inspect or check_text_layout
    for attempt in range(max_attempts):
        fig = build(attempt)
        try:
            issues = list(inspect(fig))
        except Exception:
            plt.close(fig)
            raise
        if not issues:
            return fig
        plt.close(fig)
        if attempt + 1 < max_attempts:
            adjust(issues, attempt)
    raise RuntimeError("Layout did not pass: " + "; ".join(map(str, issues)))


def compact_grid(width_mm=170, *, row_heights_mm=(34,), column_weights=(1,1),
                 left_mm=13, right_mm=5, top_mm=4, bottom_mm=12,
                 row_gap_mm=11, column_gap_mm=11, legend_mm=0, legend_gap_mm=3,
                 dpi=150):
    """Create a generic physical panel grid with ONE layout mechanism.

    Heights and gaps refer to the plotting rectangles, not the figure as a
    whole. Optional legend strip is separate from rows, so a small legend
    does not multiply GridSpec row spacing. Returns (fig, rows, legend_ax).
    Choose all dimensions based on real labels, not a fixed reference image.
    For equally weighted square validation panels, use row height equal
    to the computed panel width; with two equal columns this is
    (width_mm-left_mm-right_mm-column_gap_mm)/2. Set equal aspect explicitly.
    Use legend_ax.legend(handles=[...], labels=[...], ...) rather than
    passing a list of artists as its sole positional argument.
    """
    heights=tuple(float(x) for x in row_heights_mm)
    weights=tuple(float(x) for x in column_weights)
    dimensions=(width_mm,left_mm,right_mm,top_mm,bottom_mm,row_gap_mm,
                column_gap_mm,legend_mm,legend_gap_mm,dpi,*heights,*weights)
    if not all(math.isfinite(x) and x>=0 for x in dimensions):
        raise ValueError("Invalid physical grid dimensions")
    if not heights or not weights or min(heights)<=0 or min(weights)<=0 or dpi<=0:
        raise ValueError("Rows, column weights and dpi must be positive")
    legend_total=legend_mm+legend_gap_mm if legend_mm else 0
    usable=width_mm-left_mm-right_mm-column_gap_mm*(len(weights)-1)
    if usable<=0:
        raise ValueError("No horizontal plotting space")
    widths=[usable*w/sum(weights) for w in weights]
    height_mm=top_mm+bottom_mm+sum(heights)+row_gap_mm*(len(heights)-1)+legend_total
    fig=plt.figure(figsize=(width_mm/25.4,height_mm/25.4),dpi=dpi,layout="none")
    cursor=height_mm-top_mm
    legend_ax=None
    if legend_mm:
        legend_ax=fig.add_axes([left_mm/width_mm,(cursor-legend_mm)/height_mm,
                               (width_mm-left_mm-right_mm)/width_mm,legend_mm/height_mm])
        legend_ax.axis("off")
        cursor-=legend_total
    rows=[]
    for h in heights:
        cursor-=h
        x=left_mm
        row=[]
        for w in widths:
            row.append(fig.add_axes([x/width_mm,cursor/height_mm,w/width_mm,h/height_mm]))
            x+=w+column_gap_mm
        rows.append(row)
        cursor-=row_gap_mm
    return fig,rows,legend_ax

def check_geometry(ax, *, objects=(), groups=(), tolerance_mm=0.15):
    """Check explicitly designated 2D geometry for clipping and rectangular enclosure.

    objects: (name, artist) pairs for shapes that must be fully visible in ax.
    groups: (name, enclosing_artist, member_artists) tuples.
    This is a bounding-box check, not proof of physical validity or exact
    containment in a nonrectangular region. Do not use on deliberately clipped data.
    """
    fig=ax.figure
    fig.canvas.draw()
    renderer=fig.canvas.get_renderer()
    tol=tolerance_mm*fig.dpi/25.4
    def contains(outer,inner):
        return (inner.x0>=outer.x0-tol and inner.x1<=outer.x1+tol
                and inner.y0>=outer.y0-tol and inner.y1<=outer.y1+tol)
    issues=[]
    for name,artist in objects:
        if not contains(ax.bbox,artist.get_window_extent(renderer)):
            issues.append(f"Geometry clipped by axes: {name}")
    for name,outer,members in groups:
        bounds=outer.get_window_extent(renderer)
        for member in members:
            if not contains(bounds,member.get_window_extent(renderer)):
                issues.append(f"Region does not enclose member: {name}")
    return issues


def relative_error_band(ax, fraction, *, color="#DCE1E5", alpha=.65, **kwargs):
    """Shade a relative error criterion for positive reference values.

    Set final axis limits first. fraction is nonnegative (0.15 means 15%).
    The band extends over the entire nonnegative visible x-range; preserve
    limits and axis scaling. It DOES NOT set equal aspect. For 1:1 validation
    explicitly set ax.set_aspect("equal", adjustable="box") with identical
    x and y limits. This is a tolerance band, not a confidence interval.
    """
    if not math.isfinite(fraction) or fraction<0:
        raise ValueError("fraction must be finite and nonnegative")
    xlim,ylim=ax.get_xlim(),ax.get_ylim()
    lo,hi=sorted(xlim)
    lo=max(0,lo)
    if hi<=lo:
        raise ValueError("No positive reference range")
    x=[lo,hi]
    band=ax.fill_between(x,[(1-fraction)*v for v in x],
                         [(1+fraction)*v for v in x],
                         color=color,alpha=alpha,**kwargs)
    ax.set_xlim(xlim)
    ax.set_ylim(ylim)
    return band


def check_panel_separation(fig, *, pairs, gap_mm=1.0):
    """Measure separation of explicit neighboring panels including their decorations.

    pairs: (first_ax, second_ax, direction) where direction is 'vertical'
    (first is above second) or 'horizontal' (first is left of second).
    Uses tight bounding rectangles, a conservative test for chosen neighbors.
    """
    fig.canvas.draw()
    renderer=fig.canvas.get_renderer()
    mm=25.4/fig.dpi
    problems=[]
    for a,b,direction in pairs:
        x=a.get_tightbbox(renderer);y=b.get_tightbbox(renderer)
        if x is None or y is None:
            continue
        if direction=="vertical":
            gap=(x.y0-y.y1)*mm
        elif direction=="horizontal":
            gap=(y.x0-x.x1)*mm
        else:
            raise ValueError("direction must be vertical or horizontal")
        if gap<gap_mm-.05:
            problems.append(f"{direction} panel gap {gap:.2f} mm < {gap_mm:.2f} mm")
    return problems

def mixed_grid(width_mm=170, *, rows=((40,(1,)),(40,(1,1))),
               left_mm=14,right_mm=7,top_mm=7,bottom_mm=13,
               row_gap_mm=14,column_gap_mm=15,dpi=200):
    """Physical-size grid with independently weighted columns per row.
    rows contains (plot_height_mm, column_weights) for each row.
    Can compose one full-width view and multiple detail views, or any
    other row structure. Choose row heights based on geometry and labels.
    Returns fig, list of lists of axes. No automatic layout engine.
    """
    rows=tuple((float(h),tuple(float(w) for w in weights)) for h,weights in rows)
    margins=(width_mm,left_mm,right_mm,top_mm,bottom_mm,row_gap_mm,column_gap_mm,dpi)
    if not all(math.isfinite(v) and v>=0 for v in margins) or dpi<=0:
        raise ValueError("Invalid grid dimensions")
    if not rows or any(not ws or not math.isfinite(h) or h<=0 or
                      any(not math.isfinite(w) or w<=0 for w in ws) for h,ws in rows):
        raise ValueError("Invalid rows")
    height=top_mm+bottom_mm+sum(h for h,ws in rows)+row_gap_mm*(len(rows)-1)
    if any(width_mm-left_mm-right_mm-column_gap_mm*(len(ws)-1)<=0 for h,ws in rows):
        raise ValueError("No available panel width")
    fig=plt.figure(figsize=(width_mm/25.4,height/25.4),dpi=dpi,layout="none")
    y=height-top_mm
    axes=[]
    for h,ws in rows:
        y-=h
        available=width_mm-left_mm-right_mm-column_gap_mm*(len(ws)-1)
        x=left_mm
        group=[]
        for w in ws:
            ww=available*w/sum(ws)
            group.append(fig.add_axes([x/width_mm,y/height,ww/width_mm,h/height]))
            x+=ww+column_gap_mm
        axes.append(group)
        y-=row_gap_mm
    return fig,axes


def paired_metrics(reference, predicted, *, tolerance=None, min_abs_reference=0.0):
    """Compute paired MAE/RMSE, and MAPE/within-tolerance when valid.
    Inputs must have identical shapes; nonfinite pairs excluded and counted.
    Relative metrics are None if ANY retained reference is at or below the
    absolute reference floor (zero by default). No silent near-zero filtering.
    Returns a plain dict: n, excluded, mae, rmse, mape_pct, within_pct.
    Use direct keys, e.g. m["mae"], and Python format spec ".1f", not "%.1f".
    tolerance is fractional relative error, e.g. 0.12. Results use percent
    for mape_pct and within_pct. MAE/RMSE retain original physical units.
    """
    import numpy as np
    ref=np.asarray(reference,dtype=float)
    pred=np.asarray(predicted,dtype=float)
    if ref.shape!=pred.shape:
        raise ValueError("Paired arrays must have identical shape")
    if not math.isfinite(min_abs_reference) or min_abs_reference<0:
        raise ValueError("Invalid reference floor")
    if tolerance is not None and (not math.isfinite(tolerance) or tolerance<0):
        raise ValueError("Invalid tolerance")
    valid=np.isfinite(ref)&np.isfinite(pred)
    r,p=ref[valid],pred[valid]
    if not len(r):
        raise ValueError("No finite paired observations")
    delta=p-r
    out=dict(n=int(len(r)),excluded=int(ref.size-len(r)),
             mae=float(np.mean(np.abs(delta))),rmse=float(np.sqrt(np.mean(delta**2))),
             mape_pct=None,within_pct=None)
    if np.all(np.abs(r)>min_abs_reference):
        relative=np.abs(delta/r)
        out["mape_pct"]=float(100*np.mean(relative))
        if tolerance is not None:
            out["within_pct"]=float(100*np.mean(relative<=tolerance+1e-12))
    return out


def check_axis_labels(ax, *, labels=(), obstacles=(), gap_mm=0.7):
    """Check chosen annotation artists against other labels and obstacles.
    labels and obstacles: iterables of (name, artist) pairs, NOT bare artists.
    Returns a list of collision messages; an empty list indicates no detected
    collision for the designated objects. Act on any returned messages.
    Supply only objects that must not touch; do not include intended
    annotation targets or background patches. Conservative bbox test.
    """
    fig=ax.figure;fig.canvas.draw();renderer=fig.canvas.get_renderer()
    gap=gap_mm*fig.dpi/25.4
    def box(a):
        return a.get_window_extent(renderer)
    def touches(a,b):
        return not (a.x1+gap<=b.x0 or b.x1+gap<=a.x0 or
                    a.y1+gap<=b.y0 or b.y1+gap<=a.y0)
    problems=[]
    labels=[(name,a) for name,a in labels if a.get_visible()]
    for i,(name,a) in enumerate(labels):
        for other,b in labels[i+1:]+list(obstacles):
            if b.get_visible() and touches(box(a),box(b)):
                problems.append(f"Annotation collision: {name} / {other}")
    return problems

def project_xyz(points, *, azimuth_deg=30, elevation_deg=25, scale=(1,1,1)):
    """Project (...,3) physical coordinates onto a common 2D orthographic basis.
    x is generally the long axis, y transverse, z vertical.
    scale permits declared schematic distortion; use (1,1,1) for true
    orthographic geometry. All related geometry must use the same transform.
    Returns (...,2) coordinates. This does not perform visibility sorting.
    """
    import numpy as np
    xyz=np.asarray(points,dtype=float)
    factors=np.asarray(scale,dtype=float)
    if xyz.ndim<1 or xyz.shape[-1]!=3 or not np.all(np.isfinite(xyz)):
        raise ValueError("Expected finite (...,3) points")
    if factors.shape!=(3,) or not np.all(np.isfinite(factors)) or np.any(factors<=0):
        raise ValueError("Expected three positive scale factors")
    if not math.isfinite(azimuth_deg) or not math.isfinite(elevation_deg):
        raise ValueError("Angles must be finite")
    a,e=np.deg2rad([azimuth_deg,elevation_deg])
    basis=np.array([[np.cos(a),-np.sin(a),0],
                    [np.sin(a)*np.sin(e),np.cos(a)*np.sin(e),np.cos(e)]])
    return (xyz*factors)@basis.T


def fit_geometry(ax, points, *, padding=(0.08,0.08), equal=True):
    """Set limits from ALL required projected/plan geometry points.
    padding is fractional expansion on each side in x and y, not a crop.
    Add annotation endpoints to points or reserve larger padding when needed.
    Returns (xlim,ylim); preserves exact local aspect when equal=True.
    """
    import numpy as np
    pts=np.asarray(points,dtype=float).reshape(-1,2)
    pad=np.asarray(padding,dtype=float)
    if not len(pts) or not np.all(np.isfinite(pts)) or pad.shape!=(2,) or not np.all(np.isfinite(pad)) or np.any(pad<0):
        raise ValueError("Invalid geometry or padding")
    low=pts.min(axis=0); high=pts.max(axis=0); span=high-low
    span=np.where(span>0,span,max(float(span.max()),1)*.05)
    lo=low-pad*span;hi=high+pad*span
    for i in range(2):
        if hi[i]==lo[i]:lo[i]-=span[i]/2;hi[i]+=span[i]/2
    ax.set_xlim(lo[0],hi[0]);ax.set_ylim(lo[1],hi[1])
    if equal:ax.set_aspect("equal",adjustable="box")
    return ax.get_xlim(),ax.get_ylim()


def _dimension_transform(ax):
    """Affine data-to-physical-inch transform, independent of export dpi."""
    import numpy as np
    return np.asarray(ax.transData.get_affine().get_matrix(),float)[:2,:]/ax.figure.dpi


def _dimension_layout_issues(fig):
    """Detect dimension artists built before the final physical axes transform."""
    import numpy as np
    issues=[]
    for ax in fig.axes:
        for artist in ax.patches:
            stamp=getattr(artist,"_figurekit_dimension_stamp",None)
            if stamp is None or not artist.get_visible():
                continue
            label, matrix, scales=stamp
            if scales!=(ax.get_xscale(),ax.get_yscale()) or not np.allclose(
                    matrix,_dimension_transform(ax),rtol=1e-7,atol=1e-8):
                issues.append(f"Stale dimension layout: {label}; rebuild after final axes limits/aspect")
    return issues


def dimension_line(ax, start, end, label, *, offset_pt=12, text_gap_pt=4,
                   color="#30353A", lw=.7, fontsize=8, rotate=False):
    """Draw dimension between two 2D data points after final axes layout.
    Offset is perpendicular in physical points, signed relative to start->end.
    Label MUST be supplied from known physical dimensions (not projection).
    text_gap_pt is the minimum rendered text-edge gap from the dimension line,
    not the distance from its center. Reserve adequate space before drawing.
    Returns dict containing arrow, two extensions, and text for collision checks.
    Rebuild after changing axes limits, aspect or figure geometry.
    export_figure rejects a stale dimension transform; dpi alone is allowed.
    """
    import numpy as np
    from matplotlib.patches import FancyArrowPatch
    fig=ax.figure;fig.canvas.draw()
    stamp=(str(label),_dimension_transform(ax).copy(),(ax.get_xscale(),ax.get_yscale()))
    p,q=ax.transData.transform(np.asarray([start,end],dtype=float))
    v=q-p;length=np.linalg.norm(v)
    if not np.isfinite(length) or length<1e-8:
        raise ValueError("Distinct finite dimension endpoints required")
    if not math.isfinite(offset_pt) or not math.isfinite(text_gap_pt) or text_gap_pt<0:
        raise ValueError("Invalid dimension offset")
    normal=np.array([-v[1],v[0]])/length
    pixels=fig.dpi/72
    u=p+normal*offset_pt*pixels;w=q+normal*offset_pt*pixels
    inv=ax.transData.inverted()
    direction=1 if offset_pt>=0 else -1
    ex=[]
    for src,dst in ((p,u),(q,w)):
        pts=inv.transform([src,dst+normal*direction*2*pixels])
        line,=ax.plot(pts[:,0],pts[:,1],color=color,lw=lw,clip_on=False,scalex=False,scaley=False)
        ex.append(line)
    arrow=FancyArrowPatch(inv.transform(u),inv.transform(w),arrowstyle="<->",
                         mutation_scale=7,shrinkA=0,shrinkB=0,color=color,
                         linewidth=lw,clip_on=False)
    ax.add_patch(arrow)
    arrow._figurekit_dimension_stamp=stamp
    midpoint=(u+w)/2
    angle=math.degrees(math.atan2(v[1],v[0]))
    if angle>90:angle-=180
    if angle<-90:angle+=180
    txt=ax.text(*inv.transform(midpoint),label,ha="center",va="center",color=color,
                fontsize=fontsize,rotation=angle if rotate else 0,clip_on=False)
    # Gap is measured from the rendered text boundary, not its center.
    # The projected bounding rectangle is conservative for rotated text.
    fig.canvas.draw()
    bbox=txt.get_window_extent(fig.canvas.get_renderer())
    corners=np.array([[bbox.x0,bbox.y0],[bbox.x0,bbox.y1],
                      [bbox.x1,bbox.y0],[bbox.x1,bbox.y1]])
    outward=normal*direction
    nearest=float(np.min((corners-midpoint)@outward))
    shift=max(0.0,text_gap_pt*pixels+0.5*lw*pixels-nearest)
    txt.set_position(inv.transform(midpoint+outward*shift))
    txt._figurekit_dimension_text=True
    return dict(arrow=arrow,extensions=tuple(ex),text=txt)


def grid_lines(ax, x_positions, y_positions, *, bounds=None,
               color="#A8BBC7", lw=.35, zorder=1):
    """Draw orthogonal 2D grid from explicit coordinate arrays.
    bounds=(xmin,xmax,ymin,ymax) limits grid segments. For conceptual
    grids do not report spacing as measured or computed. Draw solid
    geometry over grid using higher zorder. Returns LineCollection.
    """
    import numpy as np
    from matplotlib.collections import LineCollection
    x=np.asarray(x_positions,dtype=float);y=np.asarray(y_positions,dtype=float)
    if x.ndim!=1 or y.ndim!=1 or not len(x) or not len(y) or not np.all(np.isfinite(x)) or not np.all(np.isfinite(y)):
        raise ValueError("Expected finite nonempty 1D grid coordinates")
    a,b,c,d=tuple(bounds) if bounds is not None else (x.min(),x.max(),y.min(),y.max())
    if not all(math.isfinite(v) for v in (a,b,c,d)) or not (a<b and c<d):
        raise ValueError("Invalid grid bounds")
    segments=[[(v,c),(v,d)] for v in x if a<=v<=b]+[[(a,v),(b,v)] for v in y if c<=v<=d]
    art=LineCollection(segments,colors=color,linewidths=lw,zorder=zorder)
    ax.add_collection(art,autolim=False)
    return art

def project_oblique(points, *, receding_deg=35, depth_factor=0.5, scale=(1,1,1)):
    """Oblique technical projection, with x horizontal and z vertical.
    y recedes at receding_deg, shortened by depth_factor. It is not a
    metrically true orthographic view. Declare schematic projection or
    distortion as appropriate. Use true local coordinates for measurements.
    Apply the same transform to all vertices and dimension endpoints.
    """
    import numpy as np
    xyz=np.asarray(points,dtype=float)
    factors=np.asarray(scale,dtype=float)
    if xyz.ndim<1 or xyz.shape[-1]!=3 or not np.all(np.isfinite(xyz)):
        raise ValueError("Expected finite (...,3) points")
    if factors.shape!=(3,) or not np.all(np.isfinite(factors)) or np.any(factors<=0):
        raise ValueError("Expected three positive scale factors")
    if not math.isfinite(receding_deg) or not math.isfinite(depth_factor) or depth_factor<=0:
        raise ValueError("Invalid receding angle or depth factor")
    angle=np.deg2rad(receding_deg)
    basis=np.array([[1,depth_factor*np.cos(angle),0],
                    [0,depth_factor*np.sin(angle),1]])
    return (xyz*factors)@basis.T


def box_geometry(lower, upper):
    """Return shared vertex, edge and face topology for a rectangular solid.
    lower, upper are finite (x,y,z) corners, upper strictly greater.
    Returns a tuple (vertices, edges, faces), NOT a dict.
    Unpack: vertices, edges, faces = box_geometry(lower, upper).
    vertices: ndarray (8,3); edges: 12 vertex-index pairs;
    faces: named index tuples for x_min/x_max/y_min/y_max/z_min/z_max.
    No drawing, material, visibility or physical boundary condition implied.
    """
    import numpy as np
    a=np.asarray(lower,dtype=float);b=np.asarray(upper,dtype=float)
    if a.shape!=(3,) or b.shape!=(3,) or not np.all(np.isfinite([a,b])) or np.any(b<=a):
        raise ValueError("Expected finite lower and upper corners")
    vertices=np.array([[a[0],a[1],a[2]],[b[0],a[1],a[2]],
                       [b[0],b[1],a[2]],[a[0],b[1],a[2]],
                       [a[0],a[1],b[2]],[b[0],a[1],b[2]],
                       [b[0],b[1],b[2]],[a[0],b[1],b[2]]])
    edges=((0,1),(1,2),(2,3),(3,0),(4,5),(5,6),(6,7),(7,4),
           (0,4),(1,5),(2,6),(3,7))
    faces=dict(x_min=(0,3,7,4),x_max=(1,2,6,5),
               y_min=(0,1,5,4),y_max=(3,2,6,7),
               z_min=(0,1,2,3),z_max=(4,5,6,7))
    return vertices,edges,faces

def aspect_grid(width_mm=170, *, rows, left_mm=14, right_mm=7, top_mm=7,
                bottom_mm=13, row_gap_mm=12, column_gap_mm=12,
                max_row_height_mm=None, dpi=200):
    """Create physical axes from actual content width/height ratios.
    rows: sequence of sequences of positive ratios, one per panel.
    All panels in each row have the same physical height and their widths
    follow their own content ratio; a capped row is centered, not stretched.
    Ratios must include the intended data limits and annotation space.
    max_row_height_mm: optional positive cap; do not use a cap that makes
    physical labels unreadable. Returns (fig, rows_of_axes).
    Does not set data limits or replace the render-time separation check.
    """
    rows=tuple(tuple(float(a) for a in row) for row in rows)
    if not rows or any(not row or any(not math.isfinite(a) or a<=0 for a in row) for row in rows):
        raise ValueError("Expected positive finite content ratios")
    if not all(math.isfinite(v) and v>=0 for v in
               (width_mm,left_mm,right_mm,top_mm,bottom_mm,row_gap_mm,column_gap_mm,dpi)) or dpi<=0:
        raise ValueError("Invalid layout dimensions")
    if max_row_height_mm is not None and (not math.isfinite(max_row_height_mm) or max_row_height_mm<=0):
        raise ValueError("Invalid row height cap")
    available=width_mm-left_mm-right_mm
    spec=[]
    for row in rows:
        usable=available-column_gap_mm*(len(row)-1)
        if usable<=0:raise ValueError("No available panel width")
        h=usable/sum(row)
        if max_row_height_mm is not None:h=min(h,max_row_height_mm)
        widths=[a*h for a in row]
        spec.append((h,widths))
    height=top_mm+bottom_mm+sum(h for h,_ in spec)+row_gap_mm*(len(rows)-1)
    fig=plt.figure(figsize=(width_mm/25.4,height/25.4),dpi=dpi,layout="none")
    y=height-top_mm;axes=[]
    for h,widths in spec:
        y-=h
        x=left_mm+(available-sum(widths)-column_gap_mm*(len(widths)-1))/2
        group=[]
        for w in widths:
            group.append(fig.add_axes([x/width_mm,y/height,w/width_mm,h/height]))
            x+=w+column_gap_mm
        axes.append(group);y-=row_gap_mm
    return fig,axes


def projected_cylinder(center_xy, radius, z_bounds, project, *, samples=64):
    """Return a vertical cylinder's 2D projected silhouette, rings and side edges.
    center_xy, radius and z_bounds use physical coordinates. project is a
    common affine projection callable accepting (N,3) points.
    The returned dict has silhouette, base, cap, and sides (two pairs).
    These are geometry arrays, not drawn artists. Fill the silhouette once;
    use cap and selected visible edges as needed. Do not draw a closed top
    as an actual known height when height is unknown; use a break/extension.
    Intended for nondegenerate axonometric or oblique projections.
    """
    import numpy as np
    c=np.asarray(center_xy,dtype=float)
    z=np.asarray(z_bounds,dtype=float)
    if c.shape!=(2,) or z.shape!=(2,) or not np.all(np.isfinite(c)) or not np.all(np.isfinite(z)) or z[1]<=z[0]:
        raise ValueError("Invalid center or vertical bounds")
    if not math.isfinite(radius) or radius<=0 or not isinstance(samples,int) or samples<16:
        raise ValueError("Invalid radius or sampling")
    th=np.linspace(0,2*np.pi,samples,endpoint=False)
    xy=c+radius*np.column_stack((np.cos(th),np.sin(th)))
    base=np.asarray(project(np.column_stack((xy,np.full(samples,z[0])))),float)
    cap=np.asarray(project(np.column_stack((xy,np.full(samples,z[1])))),float)
    if base.shape!=(samples,2) or cap.shape!=base.shape or not np.all(np.isfinite([base,cap])):
        raise ValueError("Projection must produce finite (N,2) points")
    vec=(cap-base).mean(axis=0)
    if np.linalg.norm(vec)<=1e-12 or not np.allclose(cap-base,vec):
        raise ValueError("Projection must be affine and show the vertical axis")
    normal=np.array([-vec[1],vec[0]])/np.linalg.norm(vec)
    dot=base@normal
    if np.ptp(dot)<=1e-12:raise ValueError("Degenerate projected cylinder")
    sides=[np.vstack((base[i],cap[i])) for i in (np.argmin(dot),np.argmax(dot))]
    # Monotone-chain convex hull; a cylinder is convex under affine projection.
    # Concatenating two full rings instead creates a self-intersecting polygon.
    pts=sorted(set(map(tuple,np.vstack((base,cap)))))
    def cross(o,a,b):
        return (a[0]-o[0])*(b[1]-o[1])-(a[1]-o[1])*(b[0]-o[0])
    lower=[];upper=[]
    for point in pts:
        while len(lower)>=2 and cross(lower[-2],lower[-1],point)<=0:lower.pop()
        lower.append(point)
    for point in reversed(pts):
        while len(upper)>=2 and cross(upper[-2],upper[-1],point)<=0:upper.pop()
        upper.append(point)
    return dict(silhouette=np.asarray(lower[:-1]+upper[:-1]),base=base,cap=cap,sides=sides)

def check_annotation_clearance(ax, *, labels=None, boundaries=(), obstacles=(), gap_mm=0.4,
                               include_decorations=True):
    """Check actual text bounds against titles, visible spines and selected line paths.

    labels: optional (name, Text) pairs; default nonempty visible ax.texts.
    boundaries: (name, Line2D) pairs for specific physical edges that text
    must not cross, NOT background grids, targets or all artists.
    obstacles: (name, artist) pairs for solid objects that text must avoid.
    Text bounds include visible background patches. Line clearance includes
    half the visible stroke width. Tests transformed line segments, not
    their entire bounding rectangle.
    Annotation arrow paths are excluded from its text bbox. This is an
    engineering annotation check, not intended for dense statistical labels.
    """
    import numpy as np
    from matplotlib.text import Text
    from matplotlib.transforms import Bbox
    from matplotlib.path import Path
    fig=ax.figure;fig.canvas.draw();renderer=fig.canvas.get_renderer()
    if not math.isfinite(gap_mm) or gap_mm<0:raise ValueError("Invalid gap")
    gap=gap_mm*fig.dpi/25.4
    if labels is None:
        labels=[(a.get_text(),a) for a in ax.texts]
    def visible(a):
        return a.get_visible() and bool(a.get_text().strip())
    labels=[(n,a) for n,a in labels if visible(a)]
    def bbox(a):
        b=Text.get_window_extent(a,renderer=renderer)
        patch=a.get_bbox_patch()
        return Bbox.union([b,patch.get_window_extent(renderer)]) if patch is not None and patch.get_visible() else b
    decorations=[]
    lines=list(boundaries)
    obstacles=list(obstacles)
    if include_decorations:
        decorations.extend((t.get_text(),t) for t in
            (ax.title,ax._left_title,ax._right_title) if visible(t))
        if ax.axison:
            for axis in (ax.xaxis,ax.yaxis):
                if not axis.get_visible():continue
                lo,hi=sorted(axis.get_view_interval())
                decorations.extend((t.get_text(),t) for t in (axis.label,axis.offsetText) if visible(t))
                for tick in axis.get_major_ticks()+axis.get_minor_ticks():
                    if tick.get_visible() and lo-1e-10<=tick.get_loc()<=hi+1e-10:
                        decorations.extend((t.get_text(),t) for t in (tick.label1,tick.label2) if visible(t))
            if ax.get_frame_on():
                lines.extend((f"{n} spine",a) for n,a in ax.spines.items() if a.get_visible())
    issues=[]
    for i,(name,a) in enumerate(labels):
        b=bbox(a)
        region=Bbox.from_extents(b.x0-gap,b.y0-gap,b.x1+gap,b.y1+gap)
        for other,t in labels[i+1:]+decorations:
            if a is not t and region.overlaps(bbox(t)):
                issues.append(f"Text clearance: {name} / {other}")
        for other,solid in obstacles:
            if solid.get_visible() and region.overlaps(solid.get_window_extent(renderer)):
                issues.append(f"Text covers solid: {name} / {other}")
        for other,line in lines:
            if not line.get_visible():continue
            path=line.get_transform().transform_path(line.get_path())
            vertices=np.asarray(path.vertices)
            if len(vertices)<2:continue
            stroke=max(0.0,float(line.get_linewidth()))*fig.dpi/144
            test_region=Bbox.from_extents(region.x0-stroke,region.y0-stroke,region.x1+stroke,region.y1+stroke)
            # Nonfilled path intersection also detects a segment contained in bbox.
            if path.intersects_bbox(test_region,filled=False) or np.any(
                (vertices[:,0]>=test_region.x0)&(vertices[:,0]<=test_region.x1)&
                (vertices[:,1]>=test_region.y0)&(vertices[:,1]<=test_region.y1)):
                issues.append(f"Text crosses boundary: {name} / {other}")
    return issues

def place_label(ax, text, *, candidates, fixed_labels=None, boundaries=(),
                obstacles=(), gap_mm=0.4, inside_axes=True):
    """Try ordered positions of a free label, using its existing coordinates.

    candidates: finite (x,y) positions, in the existing Text/Annotation text
    coordinate system. fixed_labels: (name, Text) pairs; default other ax.texts.
    boundaries: (name, line artist) pairs for edges that text must avoid.
    obstacles: (name, artist) pairs for solid objects the text must not
    cover or be hidden by. Conservative rendered bounding-box test; exclude
    intended targets and background. Leader clearance is checked separately.
    Use only for freely movable text or an Annotation with a fixed xy target.
    Never move dimension_line text or text with a separately drawn leader:
    rebuild that dimension/leader as a unit instead. Call after final layout.
    Select the first collision-free position inside the chosen region and return
    (x,y). With inside_axes=False, allow reserved figure margins but reject
    overlap with other panels or figure notes. On failure restore the original
    position and raise RuntimeError with measured rejection reasons.
    Rejects dimension_line text and checks an Annotation leader against
    fixed label text bounds. Its fixed xy target is not changed.
    Does not change data, axis limits, font size or scientific meaning.
    """
    import numpy as np
    from matplotlib.text import Text, Annotation
    from matplotlib.transforms import Bbox
    if getattr(text,"_figurekit_dimension_text",False):
        raise ValueError("Dimension text must be rebuilt with its dimension line")
    if text.axes is not ax or not text.get_visible() or not text.get_text().strip():
        raise ValueError("Expected a visible, nonempty text on ax")
    if not math.isfinite(gap_mm) or gap_mm<0:
        raise ValueError("Invalid gap")
    if fixed_labels is None:
        fixed_labels=[(a.get_text(),a) for a in ax.texts if a is not text]
    fixed_labels=[(n,a) for n,a in fixed_labels if a is not text]
    boundaries=list(boundaries)
    obstacles=list(obstacles)
    positions=np.asarray(list(candidates),float)
    if positions.ndim!=2 or positions.shape[1]!=2 or not len(positions) or not np.all(np.isfinite(positions)):
        raise ValueError("Expected nonempty finite candidate positions")
    name="__movable_label__"
    original=text.get_position()
    fig=ax.figure
    success=False
    rejected=[]
    try:
        for pos in positions:
            text.set_position(tuple(pos))
            issues=check_annotation_clearance(ax,labels=[(name,text)]+fixed_labels,
                                               boundaries=boundaries,obstacles=obstacles,gap_mm=gap_mm)
            own=[e for e in issues if e.startswith(("Text clearance: "+name+" /",
                                                    "Text crosses boundary: "+name+" /",
                                                    "Text covers solid: "+name+" /"))]
            bbox=Text.get_window_extent(text,renderer=fig.canvas.get_renderer())
            region=ax.bbox if inside_axes else fig.bbox
            gap=gap_mm*fig.dpi/25.4
            renderer=fig.canvas.get_renderer()
            # Include a rendered text background if present. A label may
            # obscure an object even when its glyphs alone do not overlap.
            patch=text.get_bbox_patch()
            if patch is not None and patch.get_visible():
                bbox=Bbox.union([bbox,patch.get_window_extent(renderer)])
            label_region=Bbox.from_extents(bbox.x0-gap,bbox.y0-gap,bbox.x1+gap,bbox.y1+gap)
            blocked=any(a.get_visible() and label_region.overlaps(a.get_window_extent(renderer))
                        for _,a in obstacles)
            inside=(bbox.x0>=region.x0+gap and bbox.x1<=region.x1-gap
                    and bbox.y0>=region.y0+gap and bbox.y1<=region.y1-gap)
            outside_conflicts=[]
            if not inside_axes:
                for i,other_ax in enumerate(fig.axes):
                    if other_ax is ax or not other_ax.get_visible():
                        continue
                    other_box=other_ax.get_tightbbox(renderer)
                    if other_box is not None and label_region.overlaps(other_box):
                        outside_conflicts.append(f"panel {i+1}")
                for i,note in enumerate(fig.texts):
                    if note.get_visible() and note.get_text().strip() and label_region.overlaps(note.get_window_extent(renderer)):
                        outside_conflicts.append(f"figure note {i+1}")
            leader_clear=True
            if isinstance(text,Annotation) and text.arrow_patch is not None and text.arrow_patch.get_visible():
                arrow=text.arrow_patch
                path=arrow.get_transform().transform_path(arrow.get_path())
                renderer=fig.canvas.get_renderer()
                for _,other in fixed_labels:
                    if not other.get_visible() or not other.get_text().strip():
                        continue
                    b=Text.get_window_extent(other,renderer=renderer)
                    region2=Bbox.from_extents(b.x0-gap,b.y0-gap,b.x1+gap,b.y1+gap)
                    if path.intersects_bbox(region2,filled=False):
                        leader_clear=False
                        break
            if inside and not own and leader_clear and not blocked and not outside_conflicts:
                success=True
                return tuple(float(v) for v in pos)
            reasons=list(own)
            if not inside:
                sides=(bbox.x0-region.x0,region.x1-bbox.x1,bbox.y0-region.y0,region.y1-bbox.y1)
                for side,clearance in zip(("left","right","bottom","top"),sides):
                    if clearance<gap:
                        reasons.append(f"{side} clearance {clearance*25.4/fig.dpi:.2f} mm < {gap_mm:.2f} mm")
            if blocked:reasons.append("solid obstacle")
            if not leader_clear:reasons.append("leader crosses fixed text")
            reasons.extend("overlaps "+item for item in outside_conflicts)
            if len(rejected)<8:
                rejected.append(f"{tuple(float(v) for v in pos)}: "+", ".join(reasons))
        raise RuntimeError("No clear candidate position: "+text.get_text()+"; "+"; ".join(rejected))
    finally:
        if not success:
            text.set_position(original)
            fig.canvas.draw()

def check_figure_notes(fig, *, notes=None, axes=None, gap_mm=0.8):
    """Check external figure-level notes against panel decoration extents.

    notes defaults to visible nonempty fig.texts, axes defaults to fig.axes.
    Intended for external captions, headers, and notes, not overlays.
    Explicit line breaks are required instead of backend-dependent auto-wrap.
    Checks canvas margins, note-to-note and note-to-panel physical gaps.
    Returns issue strings. Does not adjust layout or reduce font size.
    """
    from matplotlib.transforms import Bbox
    if not math.isfinite(gap_mm) or gap_mm<0:
        raise ValueError("Invalid figure note gap")
    fig.canvas.draw()
    renderer=fig.canvas.get_renderer()
    gap=gap_mm*fig.dpi/25.4
    notes=[a for a in (fig.texts if notes is None else notes)
           if a.get_visible() and a.get_text().strip()]
    axes=[a for a in (fig.axes if axes is None else axes) if a.get_visible()]
    boxes=[(i,a.get_tightbbox(renderer)) for i,a in enumerate(axes)]
    issues=[]
    for i,note in enumerate(notes):
        name=f"Figure note {i+1}"
        if note.get_wrap():
            issues.append(f"{name}: use explicit line breaks, not automatic wrap")
        b=note.get_window_extent(renderer)
        region=Bbox.from_extents(b.x0-gap,b.y0-gap,b.x1+gap,b.y1+gap)
        if (region.x0<fig.bbox.x0 or region.y0<fig.bbox.y0 or
                region.x1>fig.bbox.x1 or region.y1>fig.bbox.y1):
            issues.append(f"{name}: insufficient canvas margin")
        for j,panel in boxes:
            if panel is not None and region.overlaps(panel):
                issues.append(f"{name}: intersects panel {j+1} decorations")
        for j,other in enumerate(notes[i+1:],i+1):
            if region.overlaps(other.get_window_extent(renderer)):
                issues.append(f"{name}: intersects figure note {j+1}")
    return issues

def physical_grid(width_mm=170, *, rows, left_mm=14, right_mm=7,
                  top_mm=9, bottom_mm=13, row_gap_mm=14,
                  column_gap_mm=15, align="center", dpi=200):
    """Build panels from final physical bounds with a common scale per row.

    rows: sequences of (xmin,xmax,ymin,ymax) per panel. Bounds must have
    positive spans and comparable units within each row. Rows may use
    different scales, e.g. projected overview vs true local coordinates.
    Each panel gets width/height proportional to its actual physical spans;
    unequal heights are centered, top- or bottom-aligned as requested.
    Limits and equal aspect are set here: do not expand the data range just
    to make room for labels. Reserve external margins, use a short title
    or place labels within genuinely available space. For shared horizontal
    coordinates, align="bottom" aligns the physical baseline and x labels.
    Mesh step notes belong in a reserved title band (e.g. a short two-line
    ax.set_title), not a fixed negative axes coordinate below tick labels.
    Returns fig, axes.
    """
    rows=tuple(tuple(tuple(float(v) for v in bounds) for bounds in row)
               for row in rows)
    if not rows or any(not row for row in rows):
        raise ValueError("Expected nonempty rows")
    if align not in ("center","top","bottom"):
        raise ValueError("Invalid row alignment")
    margins=(width_mm,left_mm,right_mm,top_mm,bottom_mm,row_gap_mm,column_gap_mm,dpi)
    if not all(math.isfinite(v) and v>=0 for v in margins) or dpi<=0:
        raise ValueError("Invalid layout dimensions")
    available=width_mm-left_mm-right_mm
    layout=[]
    for row in rows:
        if any(len(b)!=4 or not all(math.isfinite(v) for v in b)
               or b[1]<=b[0] or b[3]<=b[2] for b in row):
            raise ValueError("Invalid physical panel bounds")
        usable=available-column_gap_mm*(len(row)-1)
        if usable<=0:raise ValueError("No available panel width")
        scale=usable/sum(b[1]-b[0] for b in row)
        dims=[((b[1]-b[0])*scale,(b[3]-b[2])*scale) for b in row]
        layout.append((max(h for _,h in dims),dims,row))
    height=top_mm+bottom_mm+sum(h for h,_,_ in layout)+row_gap_mm*(len(rows)-1)
    fig=plt.figure(figsize=(width_mm/25.4,height/25.4),dpi=dpi,layout="none")
    y=height-top_mm;axes=[]
    for row_h,dims,row in layout:
        y-=row_h
        x=left_mm;group=[]
        for (w,h),b in zip(dims,row):
            off={"center":(row_h-h)/2,"top":row_h-h,"bottom":0}[align]
            ax=fig.add_axes([x/width_mm,(y+off)/height,w/width_mm,h/height])
            ax.set_xlim(b[0],b[1]);ax.set_ylim(b[2],b[3])
            ax.set_aspect("equal",adjustable="box")
            group.append(ax);x+=w+column_gap_mm
        axes.append(group);y-=row_gap_mm
    return fig,axes

def paper_axes(ax, *, grid=True, top_right=True, spine_width=.6,
               tick_length=2.7, grid_width=.4, grid_alpha=.55):
    """Apply optional fine four-sided manuscript axes to a Cartesian panel.

    Does not set data, limits, aspect, tick locations or axis labels.
    Top/right ticks are inward with no repeated numerical labels.
    Use on ordinary linear/log data axes, not polar/3D or image-only panels.
    """
    for spine in ax.spines.values():
        spine.set_visible(True)
        spine.set_linewidth(spine_width)
        spine.set_color("#555B60")
    ax.tick_params(axis="both",which="major",direction="in",
                   length=tick_length,width=.55,top=top_right,right=top_right,
                   labeltop=False,labelright=False)
    ax.tick_params(axis="both",which="minor",direction="in",
                   length=tick_length*.55,width=.45,top=top_right,right=top_right,
                   labeltop=False,labelright=False)
    ax.set_axisbelow(True)
    ax.grid(False,which="both")
    if grid:
        ax.grid(True,which="major",color="#DCE1E5",lw=grid_width,
                alpha=grid_alpha,linestyle=":")
    return ax
