"""
main.py — Точка входу програми.
Лабораторна робота №4 — R&D міні-проєкт
"""

import os
import sys
import logging
import pandas as pd
from datetime import datetime

if sys.platform == "win32":
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")

from scraper import SmartScraper
from analysis import clean_data, run_eda, find_best_deal
from visualization import build_all_charts

logging.basicConfig(level=logging.INFO, format="%(asctime)s [%(levelname)s] %(message)s", datefmt="%H:%M:%S")
logger = logging.getLogger(__name__)

RESULTS_DIR = os.path.join(os.path.dirname(os.path.abspath(__file__)), "results")

def resolve_category(query: str) -> str:
    """Розумний маппінг назви товару на безпечну URL-категорію Розетки"""
    query_lower = query.lower().strip()
    
    # Величезна база категорій Розетки (понад 60+ напрямків)
    categories = {
        # === КОМП'ЮТЕРНА ТЕХНІКА ТА ПЕРИФЕРІЯ ===
        "ноутбук": "https://rozetka.com.ua/ua/notebooks/c80004/",
        "комп'ютер": "https://rozetka.com.ua/ua/computers/c80095/",
        "компют": "https://rozetka.com.ua/ua/computers/c80095/",
        "планшет": "https://rozetka.com.ua/ua/tablets/c130309/",
        "монітор": "https://rozetka.com.ua/ua/monitors/c80089/",
        "мишк": "https://rozetka.com.ua/ua/mouse/c80172/",
        "клавіатур": "https://rozetka.com.ua/ua/keyboards/c80171/",
        "роутер": "https://rozetka.com.ua/ua/routers/c80111/",
        "маршрутизатор": "https://rozetka.com.ua/ua/routers/c80111/",
        "веб-камер": "https://rozetka.com.ua/ua/web_cameras/c80161/",
        "принтер": "https://rozetka.com.ua/ua/printers/c80010/",
        "бфп": "https://rozetka.com.ua/ua/printers/c80010/",
        
        # === КОМПЛЕКТУЮЧІ ДЛЯ ПК ===
        "відеокарт": "https://rozetka.com.ua/ua/videocards/c80087/",
        "процесор": "https://rozetka.com.ua/ua/processors/c80083/",
        "материнськ": "https://rozetka.com.ua/ua/motherboards/c80082/",
        "оперативн": "https://rozetka.com.ua/ua/memory/c80081/",
        "жорсткий диск": "https://rozetka.com.ua/ua/hdd/c80084/",
        "ssd": "https://rozetka.com.ua/ua/ssd/c80109/",
        "блок живлення": "https://rozetka.com.ua/ua/power_supply/c80085/",
        "корпус": "https://rozetka.com.ua/ua/cases/c80090/",

        # === СМАРТФОНИ ТА ГАДЖЕТИ ===
        "телефон": "https://rozetka.com.ua/ua/mobile-phones/c80003/",
        "смартфон": "https://rozetka.com.ua/ua/mobile-phones/c80003/",
        "годинник": "https://rozetka.com.ua/ua/smart_watches/c4657496/",
        "смарт-годин": "https://rozetka.com.ua/ua/smart_watches/c4657496/",
        "фітнес": "https://rozetka.com.ua/ua/fitness_trackers/c4657481/",
        "павербанк": "https://rozetka.com.ua/ua/power_banks/c43542289/",
        "powerbank": "https://rozetka.com.ua/ua/power_banks/c43542289/",
        "чохол": "https://rozetka.com.ua/ua/cases/c4606244/",
        "кабель": "https://rozetka.com.ua/ua/cables/c80030/",

        # === АУДІО, ТВ ТА ФОТО ===
        "телевізор": "https://rozetka.com.ua/ua/tv/c80037/",
        "навушн": "https://rozetka.com.ua/ua/headphones/c80027/",
        "гарнітур": "https://rozetka.com.ua/ua/headphones/c80027/",
        "колонки": "https://rozetka.com.ua/ua/acoustics/c80100/",
        "акустич": "https://rozetka.com.ua/ua/acoustics/c80100/",
        "фотоапарат": "https://rozetka.com.ua/ua/photo/c80001/",
        "екшн-камер": "https://rozetka.com.ua/ua/action_cameras/c80002/",
        "проектор": "https://rozetka.com.ua/ua/projectors/c80086/",

        # === ВЕЛИКА ПОБУТОВА ТЕХНІКА ===
        "холодильник": "https://rozetka.com.ua/ua/refrigerators/c80125/",
        "пральн": "https://rozetka.com.ua/ua/washing_machines/c80124/",
        "сушильн": "https://rozetka.com.ua/ua/drying_machines/c80120/",
        "плита": "https://rozetka.com.ua/ua/stoves/c80122/",
        "посудомийн": "https://rozetka.com.ua/ua/dishwashers/c80123/",
        "морозильн": "https://rozetka.com.ua/ua/freezers/c80204/",
        "бойлер": "https://rozetka.com.ua/ua/water_heaters/c80131/",
        "водонагрівач": "https://rozetka.com.ua/ua/water_heaters/c80131/",
        "кондиціонер": "https://rozetka.com.ua/ua/air_conditioners/c80133/",

        # === ДРІБНА ПОБУТОВА ТЕХНІКА ===
        "мікрохвильов": "https://rozetka.com.ua/ua/microwaves/c80162/",
        "пилосос": "https://rozetka.com.ua/ua/vacuum_cleaners/c80158/",
        "робот-пилосос": "https://rozetka.com.ua/ua/robot_vacuum_cleaners/c4671569/",
        "мультиварк": "https://rozetka.com.ua/ua/multicookers/c80164/",
        "блендер": "https://rozetka.com.ua/ua/blenders/c80155/",
        "м'ясорубк": "https://rozetka.com.ua/ua/meat_grinders/c80152/",
        "мясорубк": "https://rozetka.com.ua/ua/meat_grinders/c80152/",
        "чайник": "https://rozetka.com.ua/ua/kettles/c80160/",
        "кавомашин": "https://rozetka.com.ua/ua/coffee_machines/c80163/",
        "кавоварк": "https://rozetka.com.ua/ua/coffee_machines/c80163/",
        "праск": "https://rozetka.com.ua/ua/irons/c80159/",
        "фен": "https://rozetka.com.ua/ua/hair_dryers/c80156/",
        "зволожувач": "https://rozetka.com.ua/ua/humidifiers/c80165/",

        # === ГЕЙМІНГ ТА КОНСОЛІ ===
        "playstation": "https://rozetka.com.ua/ua/consoles/c80020/",
        "xbox": "https://rozetka.com.ua/ua/consoles/c80020/",
        "консоль": "https://rozetka.com.ua/ua/consoles/c80020/",
        "приставк": "https://rozetka.com.ua/ua/consoles/c80020/",
        "геймпад": "https://rozetka.com.ua/ua/gamepads/c80024/",
        "джойстик": "https://rozetka.com.ua/ua/gamepads/c80024/",

        # === ЕНЕРГЕТИКА ТА ІНСТРУМЕНТИ ===
        "генератор": "https://rozetka.com.ua/ua/generators/c152771/",
        "зарядна станція": "https://rozetka.com.ua/ua/charging_stations/c4659812/",
        "ecoflow": "https://rozetka.com.ua/ua/charging_stations/c4659812/",
        "шуруповерт": "https://rozetka.com.ua/ua/screwdrivers/c152743/",
        "перфоратор": "https://rozetka.com.ua/ua/rotary_hammers/c152744/",
        "болгарк": "https://rozetka.com.ua/ua/angle_grinders/c152745/",
        "ліхтарик": "https://rozetka.com.ua/ua/flashlights/c82069/",
        
        # === ІНШЕ ПОПУЛЯРНЕ ===
        "шина": "https://rozetka.com.ua/ua/tires/c4330821/",
        "шини": "https://rozetka.com.ua/ua/tires/c4330821/",
        "корм": "https://rozetka.com.ua/ua/dog_food/c1451000/",

        # === ЗДОРОВ'Я ТА БЕЗПЕКА ===
        "презерватив": "https://rozetka.com.ua/ua/seksualnoe-zdorove/c4629824/",
        "контрацептив": "https://rozetka.com.ua/ua/seksualnoe-zdorove/c4629824/",
        "лубрикант": "https://rozetka.com.ua/ua/lubrikanti/c4629836/"
    }

    # 1. Спершу шукаємо точний збіг або корінь слова у нашому словнику
    for key, url in categories.items():
        if key in query_lower:
            print(f"✅ Знайдено статичну категорію для '{query}': {url}")
            return url

    # 2. Якщо слова немає у словнику - формуємо звичайний пошуковий запит (наш план Б)
    print(f"⚠️ Точної категорії не знайдено. Використовуємо глобальний пошук для '{query}'...")
    return f"https://rozetka.com.ua/ua/search/?text={query}"

def main():
    print("\n" + "=" * 60)
    print("  🛒  ПОШУК ТОВАРУ ЗА АКЦІЙНОЮ ЦІНОЮ (Smart Category Router)")
    print("=" * 60)

    # Тепер ми просто просимо назву товару
    query = input("\n📝 Введіть назву товару (напр. Планшет, Пилосос, Монітор): ").strip()
    if not query:
        query = "Ноутбук"
        print("Введено порожній рядок. Використовуємо за замовчуванням: Ноутбук")

    target_url = resolve_category(query)
    pages = 2

    print("\n" + "-" * 60 + "\n📡 ЕТАП 1: Збір даних\n" + "-" * 60)
    scraper = SmartScraper()
    
    # Передаємо і URL, і назву (щоб у Fail-safe генерувались правильні імена)
    raw_df = scraper.scrape_category(target_url, query, max_pages=pages)
    
    print("\n" + "-" * 60 + "\n🧹 ЕТАП 2: Очищення та обробка даних\n" + "-" * 60)
    df = clean_data(raw_df)
    
    os.makedirs(RESULTS_DIR, exist_ok=True)
    df.to_csv(os.path.join(RESULTS_DIR, "products.csv"), index=False, encoding="utf-8-sig")

    print("\n" + "-" * 60 + "\n🔬 ЕТАП 3: EDA Аналіз\n" + "-" * 60)
    run_eda(df)

    print("\n" + "-" * 60 + "\n📊 ЕТАП 4: Візуалізація\n" + "-" * 60)
    build_all_charts(df)

    print("\n" + "-" * 60 + "\n🧠 ЕТАП 5: Вибір найвигіднішої пропозиції\n" + "-" * 60)
    top_deals = find_best_deal(df, top_n=5)
    
    if not top_deals.empty:
        best = top_deals.iloc[0]
        
        print("\n" + "-" * 60 + "\n🛒 ЕТАП 6: Симуляція покупки\n" + "-" * 60)
        purchase_ok = scraper.add_to_cart(best["link"])
        
        print("\n" + "=" * 60 + "\n  📋  ФІНАЛЬНИЙ ЗВІТ\n" + "=" * 60)
        print(f"  🏷️  Товар:    {best['title']}")
        print(f"  🔥 Акційна:    {best['new_price']:.0f} грн (Економія {best['savings']:.0f} грн)")
        print(f"  🛒 Статус:     {'Успішно додано в кошик' if purchase_ok else 'Помилка'}")
        print("=" * 60)

if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        print("\n⛔ Програму перервано.")