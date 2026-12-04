"""Google Geocoding v4, Compute Routes ve Maps JavaScript API istemcisi."""
import requests
import numpy as np
import unicodedata
import json
from urllib.parse import quote, urlencode

BASE = 'https://routes.googleapis.com/'


def _norm(value):
    return ''.join(c for c in unicodedata.normalize('NFKD', value.casefold().replace('ı', 'i')) if c.isalnum() and not unicodedata.combining(c))


def _request(method, url, **kwargs):
    # İstisna mesajına anahtar içeren istek URL'sini yazdırma.
    try:
        response = requests.request(method, url, timeout=60, **kwargs)
    except requests.RequestException:
        raise RuntimeError('Google API bağlantısı kurulamadı.') from None
    if not response.ok:
        raise RuntimeError(f'Google API HTTP {response.status_code}. API izinlerini, kotayı ve faturalandırmayı kontrol edin.')
    return response


def geocode_neighborhoods(names, key):
    points = []
    for name in names:
        address_query = quote(f'{name} Mahallesi, Uşak Merkez, Uşak, Türkiye', safe='')
        data = _request('GET', 'https://geocode.googleapis.com/v4/geocode/address/' + address_query,
                        headers={'X-Goog-Api-Key': key},
                        params={'regionCode': 'TR', 'languageCode': 'tr'}).json()
        match = None
        for result in data.get('results', []):
            loc = result['location']
            address = result.get('formattedAddress', '')
            if (38.55 < loc['latitude'] < 38.85 and 29.20 < loc['longitude'] < 29.60
                    and _norm(name) in _norm(address) and 'usak' in _norm(address)
                    and not result.get('partialMatch', False)):
                match = {'name': name, 'address': address, 'lat': loc['latitude'], 'lng': loc['longitude']}
                break
        if match is None:
            raise RuntimeError(f'{name}: Uşak merkezde doğrulanabilir mahalle eşleşmesi bulunamadı.')
        points.append(match)
    if len({(p['lat'], p['lng']) for p in points}) != len(points):
        raise RuntimeError('Birden fazla mahalle aynı koordinata eşleşti.')
    return points


def waypoint(point):
    return {'location': {'latLng': {'latitude': point['lat'], 'longitude': point['lng']}}}


def _post(path, body, mask, key):
    return _request('POST', BASE + path, json=body, headers={
        'X-Goog-Api-Key': key, 'X-Goog-FieldMask': mask, 'Content-Type': 'application/json'
    }).json()


def matrix_paths(n, max_legs=5):
    """Her modüler adım tüm ilgili yönlü kenarları bir kez kapsar.
    Döngüler tekrarsız, en fazla beş etaplı isteklere bölünür.
    """
    for step in range(1, n):
        unseen = set(range(n))
        while unseen:
            first = min(unseen)
            cycle = [first]
            unseen.remove(first)
            j = (first + step) % n
            while j != first:
                cycle.append(j)
                unseen.remove(j)
                j = (j + step) % n
            cycle.append(first)
            chunk = min(max_legs, len(cycle)-2)
            # İki düğümlü döngüde ayrı gidiş ve dönüş çağrısı yapılır.
            for k in range(0, len(cycle)-1, chunk):
                yield cycle[k:k+chunk+1]


def route_matrix(points, key, progress=None):
    """Demo Key: Compute Routes etaplarından yönlü mesafe ve süre matrisi.
    Çok duraklı rotanın etapları kullanılır; tekil rota ile küçük farklar olabilir.
    """
    n = len(points)
    distances = np.full((n, n), np.nan)
    durations = np.full((n, n), np.nan)
    np.fill_diagonal(distances, 0)
    np.fill_diagonal(durations, 0)
    paths = list(matrix_paths(n))
    for k, path in enumerate(paths, 1):
        ordered = [waypoint(points[i]) for i in path]
        data = _post('directions/v2:computeRoutes', {
            'origin': ordered[0], 'destination': ordered[-1],
            'intermediates': ordered[1:-1], 'travelMode': 'DRIVE',
            'routingPreference': 'TRAFFIC_UNAWARE', 'optimizeWaypointOrder': False,
        }, 'routes.legs.distanceMeters,routes.legs.duration', key)
        legs = data.get('routes', [{}])[0].get('legs', []) if data.get('routes') else []
        if len(legs) != len(path)-1:
            raise RuntimeError(f'{k}. rota isteğinde etap sayısı eksik.')
        for i, j, leg in zip(path, path[1:], legs):
            distances[i, j] = leg['distanceMeters']
            durations[i, j] = float(leg['duration'].removesuffix('s'))
        if progress:
            progress(k, len(paths))
    off = ~np.eye(n, dtype=bool)
    if any(not np.all(np.isfinite(m[off])) or np.any(m[off] <= 0) for m in (distances, durations)):
        raise RuntimeError('Google Maps matrisi eksik veya geçersiz.')
    return distances, durations


def road_route(points, route, key):
    ordered = [points[i] for i in route]
    result = _post('directions/v2:computeRoutes', {
        'origin': waypoint(ordered[0]), 'destination': waypoint(ordered[-1]),
        'intermediates': [waypoint(p) for p in ordered[1:-1]],
        'travelMode': 'DRIVE', 'routingPreference': 'TRAFFIC_UNAWARE',
        'optimizeWaypointOrder': False, 'polylineQuality': 'OVERVIEW',
    }, 'routes.distanceMeters,routes.duration,routes.polyline.encodedPolyline', key)
    if not result.get('routes'):
        raise RuntimeError('Google Maps rota geometrisi döndürmedi.')
    return result['routes'][0]


def google_map_html(points, route, geometry, key):
    """Google yol polylinesini etkileşimli Google haritasında gösterir."""
    pins = []
    for order, i in enumerate(dict.fromkeys(route)):
        point = points[i]
        pins.append({'lat': point['lat'], 'lng': point['lng'],
                     'label': chr(65+order), 'name': point['name']})
    payload = json.dumps({'pins': pins, 'line': geometry['polyline']['encodedPolyline']}, ensure_ascii=True).replace('<', '\\u003c')
    url = 'https://maps.googleapis.com/maps/api/js?' + urlencode({'key': key, 'libraries': 'geometry', 'callback': 'initMap', 'loading': 'async', 'language': 'tr'})
    return """<!doctype html><html><head><meta charset="utf-8"><style>html,body,#map{height:100%;margin:0;} #status{position:absolute;z-index:10;background:white;color:#333;padding:6px;font:14px sans-serif}</style></head><body><div id="status">Google Maps yükleniyor...</div><div id="map"></div><script>
    const data = """ + payload + """;
    window.gm_authFailure = () => {document.getElementById('status').textContent='Google Maps JavaScript yetkilendirme hatası.'};
    window.initMap = function(){
      const map = new google.maps.Map(document.getElementById('map'), {center:data.pins[0],zoom:13,mapTypeId:'roadmap'});
      const bounds = new google.maps.LatLngBounds();
      const path = google.maps.geometry.encoding.decodePath(data.line);
      new google.maps.Polyline({map:map,path:path,strokeColor:'#2563eb',strokeOpacity:0.9,strokeWeight:5});
      path.forEach(p=>bounds.extend(p));
      data.pins.forEach(p=>{new google.maps.Marker({map:map,position:{lat:p.lat,lng:p.lng},label:p.label,title:p.name});bounds.extend({lat:p.lat,lng:p.lng});});
      map.fitBounds(bounds); document.getElementById('status').remove();
    };
    </script><script async src=""" + '"' + url.replace('&','&amp;') + '"' + """></script></body></html>"""
