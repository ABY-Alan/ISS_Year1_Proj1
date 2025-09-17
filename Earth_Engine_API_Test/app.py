from flask import Flask, render_template
import folium
import rasterio
import numpy as np
from folium import raster_layers

app = Flask(__name__)

@app.route("/")
def index():
    # 读取 GeoTIFF
    file_path = "LAI_2021_2023.tif"
    with rasterio.open(file_path) as src:
        lai = src.read(1)
        bounds = src.bounds

    center = [(bounds.top + bounds.bottom)/2, (bounds.left + bounds.right)/2]

    # 创建 folium 地图
    m = folium.Map(location=center, zoom_start=10, tiles=None)

    # 卫星底图
    folium.TileLayer(
        tiles='https://server.arcgisonline.com/ArcGIS/rest/services/World_Imagery/MapServer/tile/{z}/{y}/{x}',
        attr='Esri, Maxar, Earthstar Geographics, and GIS User Community',
        name='Esri Satellite',
        overlay=False,
        control=True
    ).add_to(m)

    # LAI 数据归一化
    lai_norm = (lai - np.nanmin(lai)) / (np.nanmax(lai) - np.nanmin(lai))
    lai_norm = np.nan_to_num(lai_norm)

    # 叠加 LAI 图层
    raster_layers.ImageOverlay(
        image=lai_norm,
        bounds=[[bounds.bottom, bounds.left], [bounds.top, bounds.right]],
        colormap=lambda x: (0, x, 0, x),
        opacity=0.6,
        name='LAI'
    ).add_to(m)

    folium.LayerControl().add_to(m)

    # 转为 HTML
    map_html = m._repr_html_()

    return render_template("index.html", map_html=map_html)

if __name__ == "__main__":
    app.run(debug=True)
