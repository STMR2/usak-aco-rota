import os
import pandas as pd
import streamlit as st
import streamlit.components.v1 as components
from dotenv import load_dotenv
from data.locations import MAHALLELER
from core.aco import aco, route_cost
from core.maps import geocode_neighborhoods, route_matrix, road_route, google_map_html

load_dotenv()
st.set_page_config(page_title='Uşak | ACO Rota Optimizasyonu', page_icon='⚡', layout='wide')
st.title('⚡ Uşak elektrik arıza ekibi')
st.caption('Senaryo 2 • 15 mahalle • Karınca Kolonisi Algoritması • Google Maps')
st.info('Arıza adresleri verilmediği için mahalle merkezleri kullanılır. Başlangıç seçilebilir; müdahale süreleri ve canlı trafik hesaba katılmaz.')
key = os.getenv('GOOGLE_MAPS_API_KEY', '')
if not key:
    try:
        key = st.secrets.get('GOOGLE_MAPS_API_KEY', '')
    except Exception:
        pass
if not key:
    key = st.sidebar.text_input('Google Maps API anahtarı (oturumluk)', type='password')

with st.sidebar:
    st.header('Rota ve algoritma')
    start_name = st.selectbox('Başlangıç mahallesi', MAHALLELER)
    objective = st.radio('Optimizasyon hedefi', ['Sürüş süresi', 'Yol mesafesi'])
    closed = st.checkbox('Başlangıca geri dön', value=False)
    ants = st.slider('Karınca sayısı', 5, 100, 30, 5)
    iterations = st.slider('İterasyon sayısı', 10, 300, 100, 10)
    alpha = st.slider('α – Feromon etkisi', 0.0, 5.0, 1.0, 0.1)
    beta = st.slider('β – Maliyet etkisi', 0.0, 8.0, 3.0, 0.1)
    evaporation = st.slider('ρ – Buharlaşma', 0.05, 0.95, 0.4, 0.05)
    seed = st.number_input('Rastgelelik tohumu', min_value=0, max_value=999999, value=42)

st.subheader('1. Arıza noktaları')
st.dataframe(pd.DataFrame({'Mahalle': MAHALLELER}), hide_index=True, use_container_width=True, height=250)
if st.button('Google Maps verilerini al', type='primary', disabled=not key):
    st.session_state.pop('data', None)
    st.session_state.pop('result', None)
    try:
        with st.spinner('Google Maps koordinatları alınıyor...'):
            points = geocode_neighborhoods(MAHALLELER, key)
        bar = st.progress(0, text='Yol matrisi hazırlanıyor...')
        distance, duration = route_matrix(points, key, lambda k, n: bar.progress(k/n, text=f'Rota isteği {k}/{n}'))
        bar.empty()
        st.session_state.data = (points, distance, duration)
    except Exception as exc:
        st.error(str(exc))
if not key:
    st.warning('Başlamak için kendi Google Maps API anahtarınızı girin.')
if 'data' in st.session_state:
    points, distance, duration = st.session_state.data
    with st.expander('Google Maps adresleri, koordinatları ve matrisler'):
        st.dataframe(pd.DataFrame(points), hide_index=True)
        st.write('Yol mesafesi (km)')
        st.dataframe(pd.DataFrame(distance / 1000, index=MAHALLELER, columns=MAHALLELER).round(2))
        st.write('Sürüş süresi (dk)')
        st.dataframe(pd.DataFrame(duration / 60, index=MAHALLELER, columns=MAHALLELER).round(2))
    settings = (start_name, objective, closed, ants, iterations, alpha, beta, evaporation, seed)
    st.subheader('2. Optimizasyon')
    if st.button('ACO algoritmasını çalıştır', type='primary'):
        st.session_state.pop('result', None)
        matrix = duration if objective == 'Sürüş süresi' else distance
        with st.spinner('Karıncalar rotaları araştırıyor...'):
            route, cost, history = aco(matrix, start=MAHALLELER.index(start_name), ants=ants,
                iterations=iterations, alpha=alpha, beta=beta, evaporation=evaporation, closed=closed, seed=int(seed))
        result = {'route': route, 'history': history, 'settings': settings, 'map': None}
        st.session_state.result = result
    if 'result' in st.session_state:
        result = st.session_state.result
        if settings != result['settings']:
            st.warning('Parametreler değişti. Görünen sonuç önceki çalıştırmaya aittir; yeniden çalıştırabilirsiniz.')
        route = result['route']
        a, b, c = st.columns(3)
        a.metric('Matris toplam mesafesi', f'{route_cost(distance, route)/1000:.2f} km')
        b.metric('Matris toplam sürüş süresi', f'{route_cost(duration, route)/60:.2f} dk')
        c.metric('Ziyaret edilen mahalle', len(set(route)))
        st.subheader('3. En iyi bulunan rota')
        st.write(' → '.join(MAHALLELER[i] for i in route))
        st.dataframe(pd.DataFrame([{'Sıra': j+1, 'Harita işareti': chr(65+route.index(i)), 'Mahalle': MAHALLELER[i],
            'Adres': points[i]['address'], 'Önceki noktadan km': round(distance[route[j-1],i]/1000, 2) if j else 0,
            'Önceki noktadan dk': round(duration[route[j-1],i]/60, 2) if j else 0} for j,i in enumerate(route)]), hide_index=True)
        if st.button('Google Maps üzerinde rotayı çiz', disabled=not key):
            try:
                with st.spinner('Gerçek sürüş yolu ve harita hazırlanıyor...'):
                    geometry = road_route(points, route, key)
                    result['map'] = google_map_html(points, route, geometry, key)
                    result['geometry'] = geometry
            except Exception as exc:
                st.error(str(exc))
        if result['map']:
            components.html(result['map'], height=550)
            st.caption('Google Maps • A başlangıç noktasıdır; harfler ziyaret sırasını gösterir.')
            g = result['geometry']
            st.caption(f"Çok duraklı Google rotası: {g['distanceMeters']/1000:.2f} km, {float(g['duration'].removesuffix('s'))/60:.2f} dk. Matris toplamıyla küçük farklar oluşabilir.")
        st.subheader('4. İterasyonlara göre en iyi maliyet')
        unit, divisor = ('Süre (dk)', 60) if result['settings'][1] == 'Sürüş süresi' else ('Mesafe (km)', 1000)
        st.line_chart(pd.DataFrame({unit: [x/divisor for x in result['history']]}, index=pd.Index(range(1,len(result['history'])+1), name='İterasyon')))
        st.caption('ACO sezgisel bir yöntemdir; bulunan çözümün matematiksel global optimum olduğu garanti edilmez.')
