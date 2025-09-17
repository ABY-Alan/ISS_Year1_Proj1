import folium
import rasterio
import numpy as np
from folium import raster_layers

# 读取 GeoTIFF
file_path = 'month_mean_test.tif'
with rasterio.open(file_path) as src:
    lai = src.read(1)
    bounds = src.bounds

center = [(bounds.top + bounds.bottom)/2, (bounds.left + bounds.right)/2]

# 创建空地图
m = folium.Map(location=center, zoom_start=10, tiles=None)

# 添加卫星底图
folium.TileLayer(
    tiles='https://server.arcgisonline.com/ArcGIS/rest/services/World_Imagery/MapServer/tile/{z}/{y}/{x}',
    attr='Esri, Maxar, Earthstar Geographics, and GIS User Community',
    name='Esri Satellite',
    overlay=False,
    control=True
).add_to(m)

# 添加 LAI 数据归一化
lai_norm = (lai - np.nanmin(lai)) / (np.nanmax(lai) - np.nanmin(lai))
lai_norm = np.nan_to_num(lai_norm)

raster_layers.ImageOverlay(
    image=lai_norm,
    bounds=[[bounds.bottom, bounds.left], [bounds.top, bounds.right]],
    colormap=lambda x: (0, x, 0, x),
    opacity=0.9,
    name='LAI'
).add_to(m)

folium.LayerControl().add_to(m)

# 保存 HTML
m.show_in_browser()

