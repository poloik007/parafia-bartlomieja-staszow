# Parafia św. Bartłomieja w Staszowie: prototyp nowej strony

Statyczny prototyp publikowany przez GitHub Pages.

## Automatyczna aktualizacja
Workflow `.github/workflows/aktualizacja.yml` uruchamia się co godzinę:
1. `tools/update_news.py` czyta RSS z swietybartlomiej.pl, dopisuje nowe aktualności do `news.json` i pobiera zdjęcia do `img/news/`.
2. Sprawdza stronę ogłoszeń. Gdy pojawi się nowy skan, zapisuje go w `img/ogloszenia/` i ustawia `needs_transcription: true` w `ogloszenia.json`. Strona pokazuje wtedy sam skan.
3. Zmiany są commitowane, a strona publikowana na GitHub Pages.

## Ogłoszenia jako tekst
Po nowym skanie uzupełnij w `ogloszenia.json` pola `title`, `date` (RRRR-MM-DD) i `items` (lista punktów), ustaw `needs_transcription` na `false` i zapisz. Strona pokaże tekst zamiast skanu.

## Pierwsze uruchomienie
Settings → Pages → Source: **GitHub Actions**.
