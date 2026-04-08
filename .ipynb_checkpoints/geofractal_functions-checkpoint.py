import ipywidgets as widgets
from IPython.display import display

import geopandas as gpd
import matplotlib.pyplot as plt
import numpy as np
import shapely
from shapely.geometry import box
from shapely import prepare
from matplotlib.widgets import Slider

def box_count_length(geom, grid_size):
    boundary = geom.boundary
    prepare(boundary)  
    minx, miny, maxx, maxy = geom.bounds
    xs = np.arange(minx, maxx, grid_size)
    ys = np.arange(miny, maxy, grid_size)
    xx, yy = np.meshgrid(xs, ys)
    xx, yy = xx.ravel(), yy.ravel()
    cells = shapely.box(xx, yy, xx + grid_size, yy + grid_size) 
    return shapely.intersects(boundary, cells).sum() * grid_size

def draw_map(grid_size):
    fig, ax = plt.subplots(figsize=(14, 8), facecolor="#1a1a2e")
    ax.set_facecolor("#1a1a2e")
    world = gpd.read_file("countries/ne_10m_admin_0_countries.shp")
    world = world[['ADMIN','geometry']]
    lengths = world.geometry.apply(lambda g: box_count_length(g, grid_size))
    world_plot = world.copy()
    world_plot["length"] = lengths

    world_plot.plot(
        ax=ax,
        column="length",
        cmap="plasma",
        edgecolor="#ffffff22",
        linewidth=0.3,
        legend=True,
        legend_kwds={"label": "Estimated coastline length", "shrink": 0.5}
    )

    ax.set_title(
        f"Grid size = {grid_size:.2f}°",
        color="white", fontsize=14, pad=12
    )
    ax.tick_params(colors="white")
    ax.set_axis_off()
    plt.tight_layout()
    plt.show()
    
def draw_country_boxes(country_name, grid_size):
    fig, ax = plt.subplots(figsize=(8, 8), facecolor="#1a1a2e")
    ax.set_facecolor("#1a1a2e")
    
    world = gpd.read_file("countries/ne_10m_admin_0_countries.shp")
    world = world[['ADMIN','geometry']]
    geom = world[world.ADMIN == country_name].geometry.values[0]
    boundary = geom.boundary
    prepare(boundary)
    
    minx, miny, maxx, maxy = geom.bounds
    xs = np.arange(minx, maxx, grid_size)
    ys = np.arange(miny, maxy, grid_size)
    xx, yy = np.meshgrid(xs, ys)
    xx, yy = xx.ravel(), yy.ravel()
    cells = shapely.box(xx, yy, xx + grid_size, yy + grid_size)
    hits = cells[shapely.intersects(boundary, cells)]
    
    n = len(hits)
    coast_length = n * grid_size
    
    gpd.GeoSeries(hits).plot(ax=ax, facecolor="#e94560aa", edgecolor="white", linewidth=0.3)
    gpd.GeoSeries([geom]).plot(ax=ax, facecolor="none", edgecolor="#00ffcc", linewidth=1)
    ax.set_title(
        f"{country_name} | grid={grid_size:.2f}° | boxes={n} | length={coast_length:.1f}°",
        color="white", fontsize=9
    )
    ax.set_axis_off()
    plt.show()