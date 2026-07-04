import osmnx as ox
from geopy.distance import geodesic
def download_priozersk_places():
    print("Запрос к OpenStreetMap... Пожалуйста, подождите.")
    
    place_name = "Приозерск, Ленинградская область, Россия"
    tags = {
        "amenity": ["cafe", "fast_food"],
        "tourism": ["attraction", "museum"]
    }
    
    try:
        gdf = ox.features_from_place(place_name, tags)
        gdf = gdf.reset_index()
        
        centroids = gdf['geometry'].centroid
        gdf['lat'] = centroids.y
        gdf['lon'] = centroids.x

        vokzal_cords = (61.035748, 30.102797)
        gdf['Расстояние_до_вокзала_км'] = gdf.apply(
            lambda x: geodesic(vokzal_cords, (x['lat'], x['lon'])).kilometers,
            axis=1
        )

        for col in ['name', 'amenity', 'tourism', 'Расстояние_до_вокзала_км']:
            if col not in gdf.columns:
                gdf[col] = None
        
        columns_to_keep = ['name', 'lat', 'lon', 'amenity', 'tourism', 'Расстояние_до_вокзала_км']
        existing_cols = [col for col in columns_to_keep if col in gdf.columns]
        df_clean = gdf[existing_cols].copy()
        
        if 'name' in df_clean.columns:
            df_clean['name'] = df_clean['name'].fillna("Безымянная точка")
        else:
            df_clean['name'] = "Точка без названия"
            
        df_clean.to_csv("priozersk_osm_places.csv", index=False)
        print(f"Успех! Найдено объектов: {len(df_clean)}. Данные сохранены в 'priozersk_osm_places.csv'")
        return df_clean

    except Exception as e:
        print(f"Ошибка сети или API OpenStreetMap:")
        print(f"Детали ошибки: {e}")
        return None

if __name__ == "__main__":
    download_priozersk_places()