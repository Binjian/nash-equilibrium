"""Measure domestic purchases, cross-border flows and household buying power."""

from dataclasses import dataclass
from math import nan

from .economy import Period


@dataclass(frozen=True)
class Region:
    """Regional trade values, production, prices and per-household purchases."""

    jobs: int
    wage: float
    output: float
    productivity: float
    seller_price: float
    buyer_price: float
    domestic: float
    exports: float
    imports: float
    expenses: float
    consumption: float
    cash: float


def snapshot(
    flows: tuple[Period, Period], *, integrated: bool
) -> tuple[Region, Region]:
    """Allocate each seller's actual sales to buyers in proportion to spending.

    Each buyer gets the same mix within its market. In isolation that market
    consists only of the two local firms. Payroll and dividends never cross.
    """

    def region(t: Period) -> Region:
        market = flows if integrated else (t,)
        revenue = sum(x.revenue for x in market)
        units = sum(sum(x.sales) for x in market)
        spending, sold = sum(t.spending), sum(t.sales)
        share = spending / revenue if revenue else 0
        domestic = t.revenue * share if integrated else spending
        jobs, output = sum(t.employment), sum(t.output)
        return Region(
            jobs=jobs,
            wage=sum(t.payroll) / jobs if jobs else nan,
            output=output,
            productivity=output / jobs if jobs else nan,
            seller_price=t.revenue / sold if sold else nan,
            buyer_price=revenue / units if units else nan,
            domestic=domestic,
            exports=t.revenue - domestic if integrated else 0,
            imports=spending - domestic if integrated else 0,
            expenses=spending / 2,
            consumption=share * units / 2,
            cash=t.closing.total,
        )

    return region(flows[0]), region(flows[1])


@dataclass(frozen=True)
class Scene:
    """One real simulation observation and its same-period isolation comparison."""

    period: int
    spending_rate: float
    title: str
    note: str
    seconds: float
    current: tuple[Region, Region]
    isolated: tuple[Region, Region]


# The renderer uses the notebook environment's Pillow and Matplotlib fonts.
# The economic computations above need only the standard library.
INK, MUTED, LINE = "#142F47", "#486176", "#DAE3EA"
TEAL, RUST, GOLD = "#00766F", "#BA4E1E", "#996208"
WHITE, BG = "#FFFFFF", "#F0F5F8"
WIDTH, HEIGHT = 1280, 864
FPS = 16


def _draw_scene(scene):
    """Paint the fixed layer once per observation and return its transport lanes."""
    from functools import lru_cache
    from pathlib import Path

    from matplotlib import get_data_path
    from PIL import Image, ImageDraw, ImageFont

    # Supersample the artwork and type before adding moving goods and money.
    image = Image.new("RGB", (WIDTH * 2, HEIGHT * 2), BG)
    d = ImageDraw.Draw(image)
    lanes = []

    @lru_cache
    def font(size, bold):
        face = "DejaVuSans-Bold.ttf" if bold else "DejaVuSans.ttf"
        return ImageFont.truetype(
            str(Path(get_data_path()) / "fonts/ttf" / face), size * 2
        )

    def text(x, y, label, size=20, color=INK, bold=False, align="l"):
        d.text((2 * x, 2 * y), label, color, font(size, bold), anchor=align + "m")

    def box(x, y, w, h, color, radius=0):
        d.rounded_rectangle(
            (2 * x, 2 * y, 2 * (x + w), 2 * (y + h)), radius * 2, fill=color
        )

    def polygon(points, color):
        d.polygon([(2 * x, 2 * y) for x, y in points], fill=color)

    def lane(start, end, y, amount, color):
        direction = 1 if end > start else -1
        box(min(start, end), y - 1.5, abs(end - start), 3, color)
        polygon(
            [(end, y), (end - 12 * direction, y - 7), (end - 12 * direction, y + 7)],
            color,
        )
        lanes.append((start + 12 * direction, end - 23 * direction, y, amount, color))

    def metric(x, y, label, value):
        text(x, y, label, 18, MUTED)
        text(x, y + 33, value, 27, INK, True)

    box(0, 0, WIDTH, 111, INK)
    market = "ISOLATION" if scene.current == scene.isolated else "FREE TRADE"
    text(
        32,
        29,
        f"{market}     /     HOUSEHOLD B SPENDS {scene.spending_rate:.0%}",
        17,
        "#B8D9E4",
        True,
    )
    text(30, 76, scene.title, 34, WHITE, True)
    text(1248, 29, "PERIOD", 16, "#B8D9E4", True, "r")
    text(1248, 75, str(scene.period), 36, WHITE, True, "r")

    def panel(x, name, color, pale, region, benchmark):
        box(x, 132, 398, 610, WHITE, 18)
        box(x + 20, 151, 6, 31, color, 3)
        text(x + 38, 167, name, 26, color, True)
        # Each person corresponds to a potential worker. Grey means unfilled.
        for i in range(4):
            a = x + 277 + i * 28
            fill = color if i < region.jobs else LINE
            box(a, 149, 13, 13, fill, 7)
            box(a - 4, 165, 21, 18, fill, 7)
        text(
            x + 20,
            211,
            f"{region.jobs} jobs × {region.productivity:g} per worker = {region.output:g} goods",
            17,
            INK,
            True,
        )
        metric(x + 20, 250, "Mean wage", f"{region.wage:.2f}")
        metric(x + 208, 250, "Seller price", f"{region.seller_price:.2f}")
        box(x + 13, 311, 372, 134, pale, 12)
        text(
            x + 199,
            330,
            f"{region.domestic / region.seller_price:.2f} goods",
            18,
            color,
            True,
            "m",
        )
        lane(x + 95, x + 303, 356, region.domestic / region.seller_price, color)
        lane(x + 303, x + 95, 396, region.domestic, GOLD)
        text(x + 199, 423, f"{region.domestic:.2f} paid", 18, GOLD, True, "m")
        # Factory and household at either end of the domestic market.
        a = x + 29
        polygon(
            [
                (a, 393),
                (a, 359),
                (a + 17, 368),
                (a + 17, 359),
                (a + 34, 368),
                (a + 36, 348),
                (a + 47, 348),
                (a + 50, 393),
            ],
            color,
        )
        for offset in [7, 21, 35]:
            box(a + offset, 378, 8, 8, WHITE, 1)
        a = x + 321
        polygon(
            [
                (a - 4, 369),
                (a + 23, 346),
                (a + 50, 369),
                (a + 45, 369),
                (a + 45, 393),
                (a + 1, 393),
                (a + 1, 369),
            ],
            color,
        )
        box(a + 17, 375, 12, 18, WHITE)
        text(x + 54, 419, "Firms", 16, INK, False, "m")
        text(x + 344, 419, "Homes", 16, INK, False, "m")
        metric(x + 20, 471, "Expenses / home", f"{region.expenses:.2f}")
        metric(x + 208, 471, "Buyer price", f"{region.buyer_price:.2f}")
        text(x + 20, 551, "Goods per household", 19, INK, True)
        text(x + 378, 551, f"{region.consumption:.2f}", 26, color, True, "r")
        box(x + 20, 576, 358, 13, LINE, 6)
        box(x + 20, 576, 358 * region.consumption / 25, 13, color, 6)
        tick = x + 20 + 358 * benchmark.consumption / 25
        box(tick - 2, 569, 4, 27, INK, 1)
        change = region.consumption / benchmark.consumption - 1
        text(x + 20, 617, f"Isolation    {benchmark.consumption:.2f}", 18, MUTED)
        text(
            x + 378,
            617,
            f"{change:+.1%}" if abs(change) > 0.0005 else "0.0%",
            20,
            INK,
            True,
            "r",
        )
        box(x + 20, 645, 358, 1, LINE)
        balance = region.exports - region.imports
        metric(
            x + 20,
            669,
            "Net exports",
            f"{balance:+.2f}" if abs(balance) >= 0.005 else "0.00",
        )
        metric(x + 208, 669, "Closing cash", f"{region.cash:.2f}")

    europe, china = scene.current
    panel(22, "Europe", TEAL, "#E6F5F2", europe, scene.isolated[0])
    panel(860, "China", RUST, "#FCF0E8", china, scene.isolated[1])

    def route(y, name, region, color, start, end):
        text(640, y, name, 22, color, True, "m")
        units = region.exports / region.seller_price
        text(640, y + 39, f"{units:.2f} goods", 20, INK, True, "m")
        if region.exports > 0:
            lane(start, end, y + 71, units, color)
            lane(end, start, y + 113, region.exports, GOLD)
        else:
            for offset in (71, 113):
                for x in range(467, 813, 22):
                    box(x, y + offset, 12, 3, "#B5C6D1")
        text(640, y + 144, f"{region.exports:.2f} paid", 20, GOLD, True, "m")

    text(640, 164, "CROSS-BORDER TRADE", 18, MUTED, True, "m")
    route(213, "Europe sells to China", europe, TEAL, 457, 823)
    route(421, "China sells to Europe", china, RUST, 823, 457)
    box(452, 610, 376, 126, "#E1EBF1", 14)
    text(640, 635, "WORLD TOTALS", 17, MUTED, True, "m")
    for x, label, value in [
        (547, "Produced", f"{europe.output + china.output:g}"),
        (733, "Consumed", f"{2 * (europe.consumption + china.consumption):.2f}"),
    ]:
        text(x, 674, value, 28, INK, True, "m")
        text(x, 710, label, 18, MUTED, False, "m")
    box(640, 659, 1, 57, "#B3C6D2")
    size = 22
    while size > 16 and font(size, True).getlength(scene.note) > 2 * (WIDTH - 60):
        size -= 1
    text(640, 779, scene.note, size, INK, True, "m")
    text(
        640,
        823,
        "Boxes carry goods. Coins carry payments. The dark marks show consumption under isolation.",
        19,
        MUTED,
        False,
        "m",
    )
    return image.resize((WIDTH, HEIGHT), Image.Resampling.LANCZOS), lanes


def _frame(layer, lanes, seconds):
    """Move consignments along the corresponding sales and payment arrows."""
    from PIL import ImageDraw

    frame = layer.copy()
    pen = ImageDraw.Draw(frame)
    for start, end, y, amount, color in lanes:
        # Markers indicate direction. Their spacing varies with the flow.
        count = min(5, max(1, round(amount / 7)))
        speed = 100 if color == GOLD else 80
        for k in range(count):
            progress = (seconds * speed / abs(end - start) + (k + 0.5) / count) % 1
            x = round(start + (end - start) * progress)
            size = round(9 * min(1, progress * 15, (1 - progress) * 15))
            if size < 2:
                continue
            bounds = x - size, y - size, x + size, y + size
            if color == GOLD:
                pen.ellipse(bounds, "#FFD675", outline=GOLD, width=2)
                if size >= 6:
                    pen.line((x, y - 4, x, y + 4), GOLD, width=3)
            else:
                pen.rounded_rectangle(bounds, 2, fill=color, outline=WHITE)
                pen.line((x, y - size + 1, x, y), WHITE, width=2)
    return frame


def movie(scenes: list[Scene]) -> dict[str, str]:
    """Build a self-contained notebook output with a portable animated PNG.

    With FFmpeg, add a video with native playback controls and smooth moving
    markers. The PNG cycles through the same observations without JavaScript.
    """
    from base64 import b64encode
    from io import BytesIO
    from pathlib import Path
    from shutil import which
    from subprocess import DEVNULL, PIPE, Popen
    from tempfile import TemporaryDirectory

    from PIL import Image

    if not scenes or any(s.seconds <= 0 for s in scenes):
        raise ValueError("Provide at least one scene with a positive duration")
    layers = [_draw_scene(s) for s in scenes]
    stills = [_frame(layer, lanes, 0) for layer, lanes in layers]
    # Share one palette across the two regional colors and all observations.
    palette = stills[0].quantize(colors=256)
    stills = [s.quantize(palette=palette, dither=Image.Dither.NONE) for s in stills]
    png = BytesIO()
    stills[0].save(
        png,
        format="PNG",
        save_all=True,
        append_images=stills[1:],
        duration=[round(s.seconds * 1000) for s in scenes],
        loop=0,
    )
    output = {
        "image/png": b64encode(png.getvalue()).decode("ascii"),
        "text/plain": "Domestic and cross-border trade, prices and household consumption over time.",
    }
    encoder = which("ffmpeg")
    if not encoder:
        return output

    with TemporaryDirectory() as directory:
        path = Path(directory) / "markets.mp4"
        command = [
            encoder,
            "-v",
            "error",
            "-f",
            "rawvideo",
            "-pix_fmt",
            "rgb24",
            "-s",
            f"{WIDTH}x{HEIGHT}",
            "-r",
            str(FPS),
            "-i",
            "-",
            "-an",
            "-c:v",
            "libx264",
            "-pix_fmt",
            "yuv420p",
            "-threads",
            "2",
            "-preset",
            "veryfast",
            "-crf",
            "17",
            "-movflags",
            "+faststart",
            str(path),
        ]
        try:
            with Popen(command, stdin=PIPE, stderr=DEVNULL) as process:
                elapsed = 0
                for scene, (layer, lanes) in zip(scenes, layers):
                    for _ in range(round(FPS * scene.seconds)):
                        process.stdin.write(
                            _frame(layer, lanes, elapsed / FPS).tobytes()
                        )
                        elapsed += 1
        except OSError:
            return output
        if process.returncode == 0:
            data = b64encode(path.read_bytes()).decode("ascii")
            output["text/html"] = (
                '<video controls muted playsinline loop preload="auto" '
                'aria-label="Trade between the European and Chinese markets" '
                'style="width:100%;max-width:1280px;display:block;margin:auto" '
                f'src="data:video/mp4;base64,{data}"></video>'
            )
    return output
