# NOWOCZESNE TECHNOLOGIE PRZETWARZANIA DANYCH

Cel ćwiczenia:
Celem ćwiczenia jest tworzenie obrazu Dockera z modelem ML; uruchamianie kontenera i testowanie endpointów; konfiguracja Docker Compose dla aplikacji ML.

---

# Uruchamianie aplikacji

## Lokalnie

```
python -m venv venv
venv\Scripts\activate
pip install -r requirements.txt
uvicorn app:app --host 0.0.0.0 --port 8000
```

Aplikacja będzie dostępna pod adresem `http://localhost:8000`.

## Za pomocą Dockera

```
docker build -t ml-app .
docker run -p 8000:8000 ml-app
```

## Za pomocą Docker Compose

```
docker-compose up --build
```

Uruchamia kontener z aplikacją oraz kontener z bazą Redis (zliczanie predykcji).

---

# Testowanie endpointu /predict

Przykładowe wywołanie z cURL (Windows):

```
curl -X POST http://localhost:8000/predict -H "Content-Type: application/json" -d "{\"features\": [13.2, 1.78, 2.14, 11.2, 100, 2.65, 2.76, 0.26, 1.28, 4.38, 1.05, 3.40, 1050]}"
```

Odpowiedź:

```
{"prediction": 0, "predictions_count": 1}
```

---

# Konfiguracja - zmienne środowiskowe

| Zmienna | Opis | Wartość domyślna |
|---|---|---|
| REDIS_HOST | Host bazy Redis | redis |
| REDIS_PORT | Port bazy Redis | 6379 |

# Wymagane zasoby

Aplikacja wymaga Pythona 3.12+, około 500MB RAM oraz dostępu do portów 8000 (aplikacja) i 6379 (Redis).

---

# Zrzuty ekranu

## 1. Budowa obrazu Dockera

![docker build](images/1.png)

Komenda `docker build -t ml-app .` tworzy obraz Dockera o nazwie `ml-app` na podstawie pliku Dockerfile w bieżącym katalogu. Docker pobiera bazowy obraz `python:3.12-slim`, kopiuje pliki aplikacji, instaluje zależności z `requirements.txt` i zapisuje gotowy obraz lokalnie.

## 2. Lista obrazów i uruchomienie kontenera

![docker images i docker run](images/2.png)

`docker images` wyświetla listę dostępnych lokalnie obrazów - widać wśród nich zbudowany `ml-app`. Następnie `docker run -p 8000:8000 ml-app` uruchamia kontener z aplikacją i mapuje port 8000 kontenera na port 8000 hosta, dzięki czemu aplikacja jest dostępna pod `http://localhost:8000`.

## 3. Test endpointu /predict bez Redis

![curl predict null](images/3.png)

Wywołanie endpointu POST `/predict` za pomocą cURL z przykładowymi cechami wina. Aplikacja zwraca prawidłową predykcję klasy (`prediction: 0`), ale `predictions_count` ma wartość `null`, ponieważ kontener z Redisem nie jest uruchomiony - aplikacja nie może połączyć się z bazą i pomija inkrementację licznika.

## 4. Log serwera uvicorn

![uvicorn log POST 200 OK](images/4.png)

Terminal, w którym działa kontener, pokazuje log uvicorna `INFO: POST /predict HTTP/1.1 200 OK` - potwierdzenie, że request z poprzedniego zrzutu został poprawnie obsłużony przez aplikację wewnątrz kontenera.

## 5. Uruchomienie Docker Compose

![docker-compose up build](images/5.png)

Komenda `docker-compose up --build` buduje obraz aplikacji i uruchamia oba serwisy zdefiniowane w `docker-compose.yml` - kontener `ml-app` oraz `ml-redis`. W logach widać start obu serwisów: najpierw Redis, potem aplikacja FastAPI (zgodnie z `depends_on`).

## 6. Działające kontenery i test z licznikiem Redis

![docker ps i curl z count](images/6.png)

`docker ps` pokazuje listę dwóch uruchomionych kontenerów (`ml-app` i `ml-redis`). Następnie wykonano dwukrotnie request POST `/predict` - wartość `predictions_count` rośnie z każdym wywołaniem (1, 2), co potwierdza, że aplikacja poprawnie komunikuje się z kontenerem Redis przez wewnętrzną sieć Dockera.

## 7. Log serwera uvicorn w trybie Compose

![uvicorn log compose](images/7.png)

Log z terminala, w którym działa `docker-compose` - widać kolejne wpisy `INFO: POST /predict HTTP/1.1 200 OK` odpowiadające wywołaniom cURL z poprzedniego zrzutu. Potwierdza to, że requesty docierają do aplikacji uruchomionej przez Compose.

## 8. Zatrzymanie Docker Compose

![docker-compose down](images/8.png)

Komenda `docker-compose down` zatrzymuje i usuwa wszystkie kontenery oraz sieć utworzone przez Compose. Po jej wykonaniu kontenery `ml-app` i `ml-redis` przestają istnieć (obrazy pozostają w systemie i mogą być ponownie wykorzystane).