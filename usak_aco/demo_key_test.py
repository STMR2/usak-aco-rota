from getpass import getpass
from urllib.parse import quote
import requests

key = getpass('Google Maps Demo Key (yazarken gorunmez): ').strip()
if not key:
    raise SystemExit('Anahtar girilmedi.')

headers = {'X-Goog-Api-Key': key}

def check(method, url, **kwargs):
    try:
        response = requests.request(method, url, timeout=30, **kwargs)
    except requests.RequestException:
        raise SystemExit('Baglanti hatasi. Internet baglantisini kontrol edin.') from None
    print('HTTP:', response.status_code)
    if not response.ok:
        try:
            error = response.json().get('error', {})
            print('Google hata kodu:', error.get('status', 'Bilinmiyor'))
            for detail in error.get('details', []):
                if 'reason' in detail:
                    print('Sebep:', detail['reason'])
        except ValueError:
            pass
        raise SystemExit('Test basarisiz.')
    return response.json()

points = []
for name in ['Atatürk', 'Aybey', 'Bozkurt']:
    print('\nGeocoding v4:', name)
    address = quote(f'{name} Mahallesi, Uşak Merkez, Uşak, Türkiye', safe='')
    data = check('GET', 'https://geocode.googleapis.com/v4/geocode/address/' + address,
                 headers=headers, params={'regionCode': 'TR', 'languageCode': 'tr'})
    results = data.get('results', [])
    if not results:
        raise SystemExit('Adres bulunamadi.')
    result = results[0]
    print(result.get('formattedAddress', ''), result['location'])
    points.append({'location': {'latLng': result['location']}})

print('\nCompute Routes (iki etap):')
data = check('POST', 'https://routes.googleapis.com/directions/v2:computeRoutes',
             headers={**headers, 'X-Goog-FieldMask': 'routes.legs.distanceMeters,routes.legs.duration'},
             json={'origin': points[0], 'intermediates': [points[1]], 'destination': points[2],
                   'travelMode': 'DRIVE', 'routingPreference': 'TRAFFIC_UNAWARE'})
legs = data.get('routes', [{}])[0].get('legs', []) if data.get('routes') else []
if len(legs) != 2:
    raise SystemExit('Beklenen iki rota etabi bulunamadi.')
for i, leg in enumerate(legs, 1):
    print(f'Etap {i}: {leg.get("distanceMeters")} metre, {leg.get("duration")}')
print('\nTEST BASARILI: Geocoding v4 ve Compute Routes calisiyor.')
