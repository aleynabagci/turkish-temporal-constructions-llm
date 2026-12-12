## İyileştirme çalışması: önce sırayı yazdırmak

**Ne denendi, neden?** Hata analizinde Qwen-7B'nin Türkçe B ve C koşullarında "önce" etiketine çöktüğünü gördük (TR-B'de 46/50, TR-C'de 48/50 "önce"). Modelden cevaptan önce kişilerin geliş sırasını açıkça yazmasını istemenin bu çöküşü azaltıp azaltmayacağını denedik. Aynı 50 vaka ve aynı 300 metin kullanıldı; yalnızca soru satırındaki talimat değişti: "Önce kişilerin geliş sırasını yaz; sırası bilinmeyenleri belirt. Son satıra yalnızca cevabı Türkçe olarak yaz: önce, sonra ya da belirlenemez." Sistem mesajındaki "Yalnızca istenen kelimeyi yaz" cümlesi, yeni talimatla çeliştiği için çıkarıldı. max_new_tokens 150'ye çıkarıldı. Puanlamada cevabın son boş olmayan satırına ana deneydeki kural (only_label) uygulandı. Ayarların ayrıntısı asama-11.md'de.

**Sonuç: İyileşme olmadı, Qwen'de doğruluk altı grubun hepsinde düştü.** (Kaynak: improvement.csv)

| Model | Dil | Koşul | Eski doğru | Yeni doğru | Fark | İkisinde doğru | Yalnız eskide | Yalnız yenide | İkisinde yanlış |
|---|---|---|---|---|---|---|---|---|---|
| Kumru-2B | TR | A | 16 | 17 | +1 | 16 | 0 | 1 | 33 |
| Kumru-2B | TR | B | 14 | 17 | +3 | 14 | 0 | 3 | 33 |
| Kumru-2B | TR | C | 15 | 14 | −1 | 13 | 2 | 1 | 34 |
| Kumru-2B | EN | A | 0 | 0 | 0 | 0 | 0 | 0 | 50 |
| Kumru-2B | EN | B | 0 | 0 | 0 | 0 | 0 | 0 | 50 |
| Kumru-2B | EN | C | 0 | 0 | 0 | 0 | 0 | 0 | 50 |
| Qwen-7B | TR | A | 33 | 18 | −15 | 17 | 16 | 1 | 16 |
| Qwen-7B | TR | B | 21 | 7 | −14 | 5 | 16 | 2 | 27 |
| Qwen-7B | TR | C | 17 | 15 | −2 | 12 | 5 | 3 | 30 |
| Qwen-7B | EN | A | 34 | 23 | −11 | 18 | 16 | 5 | 11 |
| Qwen-7B | EN | B | 30 | 9 | −21 | 7 | 23 | 2 | 18 |
| Qwen-7B | EN | C | 37 | 14 | −23 | 13 | 24 | 1 | 12 |

Her satır 50 metin; dört eşleşik sayının toplamı 50. Fark = yeni doğru − eski doğru.

Türkçede A 33 → 18, B 21 → 7, C 17 → 15; İngilizcede A 34 → 23, B 30 → 9, C 37 → 14. Eşleşik sayılarda da yön aynı: örneğin TR-A'da 16 vaka yalnızca eski çalıştırmada doğru, yalnızca yenide doğru olan 1 vaka var.

**Düşüşün kaynağı iki dilde farklı.** Qwen'in 300 cevabının 138'i geçersiz (ana deneyde 0). İngilizcede 94 geçersiz cevabın 70'i, model uzun açıklama yazarken 150 token sınırında kesildiği için son satıra hiç ulaşmıyor. Türkçede ise geçersizlerin çoğunda (44 cevabın 42'si) son satır etiket yerine bir cümle, örneğin "Ece, Umut'tan sonra geldi." Kesilme sayısı, token sayısı yerine cümlenin yarıda bitmesine bakan yaklaşık bir kuralla bulundu. Yalnızca eski çalıştırmada doğru olan 100 vakanın 74'ünde yeni cevap geçersiz; ama bu oran İngilizcede 63'te 57, Türkçede 37'de yalnızca 17. Yani İngilizcedeki düşüş büyük ölçüde format sorunlarından, Türkçedeki düşüşün yarıdan fazlası ise geçerli ama yanlış cevaplardan geliyor.

**Geçerli cevaplara bakınca iki dil ayrılıyor.** İngilizcede model cevabı bitirebildiğinde çoğunlukla doğru: A'da 24 geçerli cevabın 23'ü, B'de 12'nin 9'u, C'de 20'nin 14'ü. Türkçede ise "önce" eğilimi sürüyor: B'de 28 geçerli cevabın 20'si, C'de 38'in 31'i "önce"; geçerli cevaplarda doğruluk 0,25–0,45 arasında kalıyor. Aynı geçerli metinlerde ana deneyle karşılaştırınca Türkçede A'da 27 → 18, B'de 13 → 7 düşüş var, C'de fark küçük (14 → 15). Yani sırayı yazdırmak, İngilizcede tamamlanan cevaplarda A koşulunda doğruluğu artırmış gibi görünüyor (aynı 24 metinde 19 → 23), B'de fark küçük (8 → 9), C'de ise düşüş var (aynı 20 metinde 17 → 14). Tamamlanan cevaplar muhtemelen daha kısa ve daha kolay vakalar olduğundan bu karşılaştırma dikkatle okunmalı.

**Kumru'nun davranışı değişmedi.** Sırayı yazmadı. Geçerli Türkçe cevaplarının hepsi yine "önce" (139/139); İngilizce cevaplarının hepsi yine geçersiz (çoğu "The answer is: before." ya da ipucu tekrarı). Küçük doğruluk farkları (+1, +3, −1) bu yüzden anlamlı değil.

**Sınırlılıklar.**
- Talimat ve sistem mesajı birlikte değişti; fark ikisinin toplam etkisi.
- 150 token İngilizce açıklamalar için kısa kaldı. Sınırı artırarak ikinci bir çalıştırma yapmadık, çünkü sonucu gördükten sonra ayarı değiştirmek yalnızca iyi çıkan sonucu raporlama riski taşır. Bunu ileride denenecek bir şey olarak bırakıyoruz.
- Kesilme sayısı yaklaşık bir kuralla bulundu; 3 İngilizce cevap muhtemelen kesilmiş ama başka alt türe girdi.

**Özet:** Bu ayarlarla "önce sırayı yaz" talimatı doğruluğu artırmadı. İngilizcede düşüş çoğunlukla format sorunlarından (özellikle 150 token sınırında kesilme), Türkçedeki düşüşün ise yarıdan fazlası geçerli ama yanlış cevaplardan geliyor; Türkçedeki "önce" eğilimi bu yöntemle değişmedi.
