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


# QC 掩膜
def maskQC(image):
    return image.updateMask(image.select('FparLai_QC').eq(0))

modis_masked = modis.map(maskQC)

# 缩放并取平均
def scale_lai(image):
    return image.select('Lai_500m').multiply(0.1).rename('LAI')
lai_scaled = modis_masked.map(scale_lai)
lai_mean = lai_scaled.mean().clip(geometry)

# 导出到 Google Drive
task = ee.batch.Export.image.toDrive(
    image=lai_mean,
    description='Mean_LAI',
    folder='GEE_Exports',
    fileNamePrefix='LAI_2001_2025',
    region=geometry,
    scale=500,
    crs='EPSG:4326',
    maxPixels=1e10
)
task.start()

# 导出 GeoTIFF 到本地
geemap.ee_export_image(
    lai_mean,
    filename='LAI_2001_2025.tif', 
    scale=500,
    region=geometry,
    file_per_band=False
)