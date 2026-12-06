# Leon AI Platform — Landing Site

Statik tanıtım veb saytı (açıq asılılıq yoxdur — xalis HTML/CSS/JS).

## Baxış

```bash
cd site
python -m http.server 8080
# brauzerdə: http://localhost:8080
```

## Struktur

| Fayl | Rol |
|------|-----|
| `index.html` | Səhifə strukturu (hero, imkanlar, arxitektura, start) |
| `styles.css` | Tünd tema — `ui/src/styles.css` dizayn tokenləri ilə uyğun |
| `script.js` | İmkanlar kartlarını status damgaları ilə render edir |

## Kontent prinsipi

README ilə eyni qayda: **yalnız kodda mövcud imkanlar** göstərilir
(iddia ≠ arzu). Status damgaları: İşləyir / Qismən / Seed / Yoxdur.
