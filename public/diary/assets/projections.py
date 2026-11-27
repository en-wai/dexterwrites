"""Rebuild the Natural Earth editorial maps and projection comparison."""
import argparse
from pathlib import Path
import struct
from urllib.request import urlopen

import matplotlib
matplotlib.use("Agg")
from matplotlib import pyplot as plt
from matplotlib.collections import PolyCollection
from pyproj import Transformer

SOURCE = ("https://raw.githubusercontent.com/nvkelso/natural-earth-vector/"
          "master/110m_physical/ne_110m_land.shp")
BACKGROUND = "#1b1528"
INK = "#9278c5"
ACCENT = "#e0c7ff"
CELLS = [(20, -5, 30, 5), (20, 55, 30, 65)]


def rings(data):
    """Read polygon parts in the Natural Earth polygon shapefile."""
    offset = 100
    while offset + 8 <= len(data):
        _, words = struct.unpack_from(">ii", data, offset)
        body = data[offset+8:offset+8+words*2]
        offset += 8 + words*2
        if struct.unpack_from("<i", body)[0] != 5:
            continue
        parts, count = struct.unpack_from("<ii", body, 36)
        offsets = list(struct.unpack_from(f"<{parts}i", body, 44)) + [count]
        points = list(struct.iter_unpack("<dd", body[44+4*parts:44+4*parts+16*count]))
        yield from (points[i:j] for i, j in zip(offsets, offsets[1:]))


def rectangle(bounds):
    west, south, east, north = bounds
    x = [west+(east-west)*i/100 for i in range(101)]
    y = [south+(north-south)*i/100 for i in range(101)]
    return ([(i,south) for i in x] + [(east,i) for i in y]
            + [(i,north) for i in reversed(x)] + [(west,i) for i in reversed(y)])


def project(transformer, points):
    x,y = zip(*points)
    return list(zip(*transformer.transform(x, [min(80,max(-72,i)) for i in y])))


def area(points):
    return abs(sum(a*d-b*c for (a,b),(c,d) in zip(points, points[1:]+points[:1]))) / 2


def canvas(ax, epsg, land, cells=True):
    pr = Transformer.from_crs(4326, epsg, always_xy=True)
    ax.set_facecolor(BACKGROUND)
    for lon in range(-180, 181, 30):
        graticule = project(pr, [(lon,i) for i in range(-70,81,2)])
        ax.plot(*zip(*graticule), color="#3a2d50", linewidth=.48, zorder=0)
    for lat in range(-60, 81, 20):
        graticule = project(pr, [(i,lat) for i in range(-180,181,3)])
        ax.plot(*zip(*graticule), color="#3a2d50", linewidth=.48, zorder=0)
    ax.add_collection(PolyCollection([project(pr,ring) for ring in land], facecolor="#70569d",
                                    edgecolor="#a58bd1", linewidth=.35))
    if cells:
        for bounds,color in zip(CELLS,("#e0c7ff","#f2ad91")):
            polygon=project(pr,rectangle(bounds))
            ax.fill(*zip(*polygon),facecolor=color,edgecolor="#fff3fd",linewidth=.8,zorder=3)
    ax.autoscale()
    ax.margins(.035)
    ax.set_aspect("equal")
    ax.axis("off")
    return pr


def main():
    parser=argparse.ArgumentParser()
    parser.add_argument("--shp",type=Path)
    parser.add_argument("--out",type=Path,default=Path("."))
    args=parser.parse_args()
    data=args.shp.read_bytes() if args.shp else urlopen(SOURCE,timeout=30).read()
    land=list(rings(data))
    assert len(land)>100
    args.out.mkdir(parents=True,exist_ok=True)
    fig,ax=plt.subplots(figsize=(8,4.7),facecolor=BACKGROUND)
    canvas(ax,8857,land)
    fig.subplots_adjust(left=.015,right=.985,top=.975,bottom=.025)
    fig.savefig(args.out/"earth.webp",dpi=185,facecolor=BACKGROUND)
    plt.close(fig)
    fig,axes=plt.subplots(1,2,figsize=(12,3.8),facecolor=BACKGROUND)
    for ax,epsg,title in zip(axes,(3857,8857),("Web Mercator","Equal Earth")):
        pr=canvas(ax,epsg,land)
        ax.set_title(title,color="#f7efff",fontweight="bold",fontsize=13)
        values=[area(project(pr,rectangle(bounds))) for bounds in CELLS]
        print(title,*[round(v/1e6) for v in values],round(values[1]/values[0],3))
    fig.subplots_adjust(left=.025,right=.975,top=.88,bottom=.04,wspace=.12)
    fig.savefig(args.out/"comparison.webp",dpi=160,facecolor=BACKGROUND)
    plt.close(fig)

    fig,ax=plt.subplots(figsize=(6,3.4),facecolor="#22182e")
    ax.set_facecolor("#22182e")
    x=[10,15,20,25,30,35,40,45,50]
    y=[50/(p*10) for p in x]
    ax.plot(x,y,marker="o",linewidth=2,color=ACCENT)
    ax.fill_between(x,y,alpha=.13,color=INK)
    ax.set(xlabel="Stop distance (pips)",ylabel="Position size (lots)",ylim=(0,.55))
    ax.tick_params(colors="#c6b4dd",labelsize=9)
    ax.xaxis.label.set_color("#ded0f3")
    ax.yaxis.label.set_color("#ded0f3")
    for spine in ax.spines.values():
        spine.set_color("#59436b")
    ax.grid(alpha=.12,color="#e0c7ff")
    fig.tight_layout(pad=1.8)
    fig.savefig(args.out/"risk.webp",dpi=150,facecolor="#22182e")


if __name__=="__main__":
    main()
