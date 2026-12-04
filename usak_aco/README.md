# Uşak Elektrik Arıza Ekibi — ACO Rota Optimizasyonu

**Senaryo 2 — Yapay Zekâ Sistemleri**

Uşak Merkez'de 15 farklı mahallede arıza bildirimi alan tek teknik ekibin araçla tüm noktaları ziyaret etmesi amaçlanır. Karınca Kolonisi Optimizasyonu (ACO) ile varsayılan olarak toplam sürüş süresi, isteğe bağlı olarak yol mesafesi azaltılır.

## Varsayımlar
- Arıza adresleri belirtilmediğinden 15 gerçek mahallenin Google Geocoding ile dönen merkez noktaları kullanılır; bunlar gerçek arıza konumları değildir.
- Ekip başlangıç mahallesinde hazır kabul edilir. Varsayılan Atatürk Mahallesi, arayüzden değiştirilebilir. Senaryo dönüş belirtmediğinden açık rota varsayılandır; kapalı tur seçilebilir.
- Müdahale süreleri, zaman pencereleri ve anlık trafik hesaba katılmaz. Sürüş süresi Google'ın trafik bağımsız tahminidir.
- ACO sezgisel bir yöntemdir; kesin global optimum garantisi yoktur. Tek yönlü yollar nedeniyle matris simetrik kabul edilmez.

## Kurulum
Python 3.11 veya üzeri önerilir. Terminali bu proje klasöründe açın.

```bash
python -m venv .venv
```

Windows PowerShell:
```powershell
.\.venv\Scripts\Activate.ps1
```
Linux/macOS:
```bash
source .venv/bin/activate
```
Aktivasyon sorununda doğrudan `.venv\Scripts\python.exe` (Windows) veya `.venv/bin/python` (Linux/macOS) kullanılabilir.

```bash
python -m pip install -r requirements.txt
```

### Google Maps API anahtarı
1. [Google Maps Demo Key](https://mapsplatform.google.com/maps-demo-key/) üzerinden kişisel hesabınızla demo anahtarınızı alın. Kart gerekmez; anahtar test amaçlı ve günlük kotaya tabidir.
2. `.env.example` dosyasını `.env` olarak kopyalayıp `GOOGLE_MAPS_API_KEY=` satırına anahtarınızı yerel olarak ekleyin. Alternatif: `.streamlit/secrets.toml` veya Streamlit parola alanı.
3. Anahtarı GitHub'a, ekran görüntüsüne veya notebook çıktısına koymayın. Tarayıcı haritasının çalışması için anahtar yerel tarayıcıya iletilir; uygulamayı herkese açık yayınlamayın.

Demo Key ile Geocoding v4 ve Compute Routes kullanılır. Compute Route Matrix desteklenmediğinden 210 yönlü bağlantı kısa çok duraklı rotaların etaplarından elde edilir; 15 köşegen öğe sıfırdır. Etap maliyetleri bağımsız tekil rota maliyetlerinden farklı olabilir. Harita Maps JavaScript API ile çizilir. Kota dolarsa ertesi gün tekrar deneyin; gereksiz veri çekmeyin.

### Çalıştırma
```bash
python -m streamlit run app.py
```
Tarayıcıda açılan sayfada Google Maps verilerini alın. Adresleri ve iki matrisi inceleyin. Başlangıç, hedef ve ACO parametrelerini seçin, algoritmayı çalıştırın ve **Google Maps üzerinde rotayı çiz** düğmesine basın. Harita ayrı düğme ile istenir, böylece her parametre denemesinde ek API çağrısı yapılmaz.

Notebook için:
```bash
python -m jupyter notebook
```
`senaryo2.ipynb` dosyasını açın ve ilk hücrede kendi bilgilerinizi doldurun. Hücreleri sırasıyla çalıştırarak gerçek verilerle sonuçları inceleyin. Notebook taslağını kendi kodunuz ve açıklamalarınızla kişiselleştirin. Öğretim elemanının özgünlük ve hazır notebook uyarısına uyun. Teslim öncesinde çıktıları temizleyin; API verisini veya anahtarını repoda yayımlamayın.

## Algoritma
Her karınca seçilen noktadan başlar. Ziyaret edilmemiş j noktası, i noktasından geçişte aşağıdaki ağırlıkla seçilir:

`w(i,j) = tau(i,j)^alpha * (1 / cost(i,j))^beta`

`p(i,j) = w(i,j) / sum(w(i,k))`, k ziyaret edilmemiş noktalardır.

Her iterasyonda bütün karıncalar rota kurar. Feromon önce `tau = (1-rho)*tau` ile buharlaşır, sonra her rota üzerinde `Q / rota_maliyeti` kadar artırılır. Daha düşük maliyetli rota daha çok feromon bırakır. En iyi bulunan rota ve maliyet saklanır. Açık rotada 14, kapalı rotada 15 geçiş vardır. Mesafe metre, süre saniye cinsinden tutulur; arayüzde km/dk gösterilir.

| Parametre | Varsayılan | İşlev |
| --- | --- | --- |
| α | 1 | Feromonun seçim üzerindeki etkisi |
| β | 3 | Kısa süre/mesafenin seçim üzerindeki etkisi |
| ρ | 0.4 | Her iterasyonda buharlaşan feromon oranı |
| Karınca | 30 | İterasyon başına rota sayısı |
| İterasyon | 100 | Tekrarlama sayısı |
| Seed | 42 | Tekrar üretilebilir rastgele seçim |

## Dosyalar
- `app.py`: Streamlit kullanıcı arayüzü
- `core/aco.py`: ACO algoritması ve maliyet hesabı
- `core/maps.py`: Geocoding, yönlü mesafe/süre matrisi, sürüş polylinesi, Google haritası
- `data/locations.py`: 15 mahalle adı
- `senaryo2.ipynb`: Öğrenci tarafından tamamlanacak deney ve açıklama taslağı
- `tests/test_aco.py`: Sentetik matrisle otomatik testler
- `requirements.txt`: Bağımlılıklar
- `.env.example`, `.streamlit/secrets.example.toml`, `.gitignore`: Anahtar yönetimi

## Test
```bash
python -m unittest discover -s tests -v
```
Testler sentetik matrisler kullanır ve API gerektirmez. Küçük yönlü örnekte tüm permütasyonlar ile karşılaştırma, 15 düğümün tek ziyaret edilmesi, tekrar üretilebilirlik ve hatalı matris kontrolü yapılır. Gerçek Google API entegrasyonu kullanıcı anahtarıyla doğrulanmalıdır. Teslim öncesi haritanın Google yol geometrisini gösterdiğini, tablonun 15 mahalle içerdiğini, grafiğin monoton olduğunu ve farklı parametrelerin çalıştığını kontrol edin.

## GitHub teslimi
1. GitHub üzerinde boş `usak-aco-rota` isimli bir repo açın.
2. Notebook ilk Markdown hücresine kendi adınız, soyadınız, tam numaranız ve gerçek repo bağlantınızı girin. Kendi açıklamalarınızı ve deney sonuçlarınızı ekleyin.
3. Çıktılarda hassas veri olmadığını doğrulayın. GitHub'a anahtarsız kaynak kodu yükleyin:

```bash
git init
git add .
git status
git commit -m "Uşak ACO rota optimizasyonu"
git branch -M main
git remote add origin https://github.com/KULLANICI_ADI/usak-aco-rota.git
git push -u origin main
```

`git status` aşamasında `.env` veya `.streamlit/secrets.toml` görünüyorsa devam etmeyin.

## Kaynaklar
- Mahalle adları: https://mahalleportal.com/merkez-usak ve https://kolaykolay.com/usak/merkez
- Geocoding v4: https://developers.google.com/maps/documentation/geocoding/geocoding
- Demo Key: https://developers.google.com/maps/documentation/javascript/demo-key
- Compute Routes: https://developers.google.com/maps/documentation/routes/reference/rest/v2/TopLevel/computeRoutes
- Maps JavaScript API: https://developers.google.com/maps/documentation/javascript
- Ödev yönergesi: kko.docx, Senaryo 2.
