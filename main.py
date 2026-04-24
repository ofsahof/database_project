import requests
import csv
import time

def fetch_anime_data(limit=100):
    url = "https://api.jikan.moe/v4/top/anime"
    anime_list = []

    page = 1
    while len(anime_list) < limit:
        params = {"page": page}
        response = requests.get(url, params=params, timeout=20)
        response.raise_for_status()
        payload = response.json()
        data = payload.get("data", [])

        if not data:
            break

        for item in data:
            if len(anime_list) >= limit:
                break

            title = item.get("title")
            title_english = item.get("title_english") or "Bilinmiyor"
            year = item.get("year") or "Bilinmiyor"
            score = item.get("score") or 0.0
            episodes = item.get("episodes") or 0
            anime_type = item.get("type") or "Bilinmiyor"
            status = item.get("status") or "Bilinmiyor"
            source = item.get("source") or "Bilinmiyor"
            rank = item.get("rank") or 0
            popularity = item.get("popularity") or 0
            members = item.get("members") or 0

            studios = [studio["name"] for studio in item.get("studios", [])]
            studio_name = studios[0] if studios else "Bilinmiyor"

            genres = [genre["name"] for genre in item.get("genres", [])]
            genre_names = ", ".join(genres)

            synopsis = (item.get("synopsis") or "").replace("\n", " ").strip()

            anime_list.append(
                [
                    title,
                    title_english,
                    year,
                    score,
                    episodes,
                    anime_type,
                    status,
                    source,
                    rank,
                    popularity,
                    members,
                    studio_name,
                    genre_names,
                    synopsis,
                ]
            )

        page += 1
        time.sleep(0.4)

    return anime_list

def save_to_csv(data, filename="anime_verileri.csv"):
    with open(filename, mode='w', newline='', encoding='utf-8') as file:
        writer = csv.writer(file)
        writer.writerow(
            [
                "Title",
                "Title_English",
                "Year",
                "Score",
                "Episodes",
                "Type",
                "Status",
                "Source",
                "Rank",
                "Popularity",
                "Members",
                "Studio",
                "Genres",
                "Synopsis",
            ]
        )
        writer.writerows(data)

if __name__ == "__main__":
    veriler = fetch_anime_data(limit=100)
    save_to_csv(veriler)
    print(f"{len(veriler)} kayıt çekildi ve anime_verileri.csv dosyasına kaydedildi!")