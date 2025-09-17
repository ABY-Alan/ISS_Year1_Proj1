import ee
import geemap

# ee.Authenticate()
ee.Initialize(project="psyched-magnet-471604-h6")


# 定义区域
geometry = ee.Geometry.Rectangle([103.5, 1.1, 104.5, 2.5])

# 数据集
modis = ee.ImageCollection('MODIS/061/MOD15A2H') \
           .filterBounds(geometry) \
           .filterDate('2001-01-01', '2025-12-31')

# 缩放并取平均
def scale_lai(image):
    fpar = image.select('Fpar_500m').multiply(0.1).rename('FPAR')
    return fpar.copyProperties(image, ['system:time_start'])
fpar_collection = modis.map(scale_lai)

# def scale_fpar(image):
#     fpar = image.select('Fpar_500m').multiply(0.1).rename('FPAR')
#     return fpar.copyProperties(image, ['system:time_start'])

# 按年、月分组
years = list(range(2001, 2026))
months = list(range(1, 13))

import folium

def plot_data(month_mean):
    center = [1.8, 104]  # [纬度, 经度]
    m = folium.Map(location=center, zoom_start=7)
    # 定义可视化参数
    vis_params = {
        'min': 0,
        'max': 10,       # 根据 LAI 的范围调整
        'palette': ['00000000', '00FF00']  # 透明黑到纯绿
    }
    
    folium.TileLayer(
        tiles = month_mean.getMapId(vis_params)['tile_fetcher'].url_format,
        attr = 'Data: MODIS via Google Earth Engine',  # 必填
        overlay = True,
        control = True
    ).add_to(m)
    m.show_in_browser()


from tqdm import tqdm
for year in tqdm(years, desc="Processing years"):
    for month in tqdm(months, desc=f"Year {year} months", leave=False):
        subset = fpar_collection.filter(ee.Filter.calendarRange(year, year, 'year')) \
                                .filter(ee.Filter.calendarRange(month, month, 'month'))
        month_mean = subset.mean().clip(geometry)
        import geemap

        geemap.ee_export_image(
            month_mean,
            filename=f'Nasa_Data/FPAR/FPAR_{year}_{month}.tif',
            scale=500,
            region=geometry,
            file_per_band=False,
            verbose=False
        )
        print()