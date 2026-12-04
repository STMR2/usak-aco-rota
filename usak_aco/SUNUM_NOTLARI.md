# Sunumda anlatılacaklar

Bu dosyayı çalışarak kendi ifadelerinizi oluşturun.

- Problem: 15 arıza noktası, tek ekip. Gezgin satıcı probleminin sabit başlangıçlı açık rota biçimi; isteğe bağlı kapalı tur.
- Google Maps neden? Kuş uçuşu mesafe araç yolunu vermez. Geocoding koordinatı; Routes API gerçek yol mesafesi ve tahmini sürüş süresini sağlar.
- Matris 15×15 = 225 öğe; köşegen sıfır, A→B ile B→A farklı olabilir.
- Karınca her adımda sadece ziyaret edilmemiş noktalar arasından olasılıkla seçim yapar. α feromon, β maliyet etkisidir.
- ρ buharlaşma oranıdır: 0.4 ise mevcut feromonun %40'ı silinir, %60'ı kalır. Daha sonra karıncalar katkı bırakır.
- Daha iyi rotalar Q/maliyet ile daha fazla feromon bırakır. Feromon bir sonraki iterasyonu etkiler.
- 30 karınca × 100 iterasyon = 3000 aday rota. Bu bütün permütasyonlar değildir; kesin optimum iddiasında bulunulmaz.
- Yakınsama grafiği her iterasyona kadar bulunan en iyi maliyettir, dolayısıyla artmaz.
- Harita Google'ın kodlanmış sürüş polylinesini çizer; dümdüz mahalle bağlantısı değildir.
- API anahtarı GitHub'da tutulmaz; .gitignore ile hariç bırakılır.

## Kendi deneyin
Aynı veride aşağıdaki üç denemeyi yap, süre ve km sonuçlarını kaydet. Hangisinin daha iyi olduğunu kendi cümlelerinle açıkla.

| Deneme | Karınca | İterasyon | α | β | ρ | Dakika | km |
|---|---:|---:|---:|---:|---:|---|---|
| 1 | 10 | 30 | 1 | 3 | 0.4 | doldur | doldur |
| 2 | 30 | 100 | 1 | 3 | 0.4 | doldur | doldur |
| 3 | 50 | 150 | 1 | 5 | 0.4 | doldur | doldur |

Not: Stokastik algoritma nedeniyle daha fazla karınca veya iterasyon her koşulda daha iyi sonuç garantilemez.
