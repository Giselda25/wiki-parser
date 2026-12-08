import csv
import json
from bs4 import BeautifulSoup
import requests

url = "https://en.wikipedia.org/wiki/List_of_best-selling_video_games"

headers = {
    "User-Agent": (
        "StudentParserBot/1.0 (https://example.com; student@example.com)"
    )
}

response = requests.get(url, headers=headers, timeout=15)
response.encoding = "utf-8"

data = []

if response.status_code == 200:
  soup = BeautifulSoup(response.text, "html.parser")
  table = soup.find("table", class_="wikitable")

  if table:
    rows = table.find_all("tr")

    # Заголовки первой строки
    header_cells = rows[0].find_all(["th", "td"])
    headers_list = [h.get_text(" ", strip=True) for h in header_cells]

    for row in rows[1:]:
      cells = row.find_all(["td", "th"])
      values = [c.get_text(" ", strip=True) for c in cells]

      # Пропуск пустых строк
      if not any(values):
        continue

      item = {}
      for i, val in enumerate(values):
        key = (
            headers_list[i]
            if i < len(headers_list) and headers_list[i]
            else f"col_{i+1}"
        )
        item[key] = val

      data.append(item)

  print(f"Спарсено строк: {len(data)}\n")
  for row_item in data[:5]:
    print(row_item)

  with open("wiki_games.json", "w", encoding="utf-8") as f:
    json.dump(data, f, ensure_ascii=False, indent=4)

  if data:
    all_keys = []
    for row_item in data:
      for k in row_item.keys():
        if k not in all_keys:
          all_keys.append(k)

    with open("wiki_games.csv", "w", encoding="utf-8-sig", newline="") as f:
      writer = csv.DictWriter(
          f, fieldnames=all_keys, delimiter=";", restval=""
      )
      writer.writeheader()
      writer.writerows(data)

  print("\nГотово! Сохранено в wiki_games.json и wiki_games.csv")
else:
  print("Ошибка загрузки страницы.")