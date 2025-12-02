import os
from typing import List
from school_logic import School, Employee  # класи для типізації

# ФАЙЛ: app2_console.py (Сценарій 2)
# Це консольна програма для розрахунку та виводу зарплат

def main() -> None:
    """
    Type Hint '-> None' означає, що функція нічого не повертає
    """

    # виводимо красивий заголовок у консоль
    print("\n" + "=" * 50)  # Множення рядків для розділювача (чисто візуально)
    print("💰  Шкільна бухгалтерія")
    print("=" * 50)

    # 1. перевірка наявності файлу
    filename: str = "workers_data.csv"

    # os.path.exists() перевіряє чи існує файл за вказаним шляхом, бо програма падала з помилкою FileNotFoundError
    if not os.path.exists(filename):
        print(f"❌ Помилка: Файл '{filename}' не знайдено!")
        print("   Будь ласка, переконайтеся, що він у цій папці.")
        return  # Вихід з функції main

    # 2. Завантаження даних
    school: School = School() # створення об'єкта класу School
    print(f"📂 Завантаження даних з '{filename}'...")

    # Блок обробки помилок (try...except)
    try:
        # Контекстний менеджер 'with open(...)', який автоматом закриває файл після завершення
        with open(filename, "r", encoding="utf-8") as f: # encoding="utf-8" обов'язковий для коректного читання кирилиці
            # f.readlines() читає всі рядки у список, який ми передаємо в метод логіки
            lines: List[str] = f.readlines()
            school.load_employees(lines)

    except Exception as e:
        print(f"❌ Помилка читання файлу: {e}") # f-string для повідомлення про помилку
        return

    if not school.employees:
        print("⚠️ Працівників не знайдено.") # перевірка на порожній список
        return

    print(f"✅ Успішно завантажено {len(school.employees)} працівників.\n")

    # 3. Вивід таблиці зарплат в консоль
    print(f"{'РОЛЬ':<12} | {'ПІБ':<35} | {'ЗАРПЛАТА'}") # <12 означає "вирівняти вліво, ширина 12 символів"
    print("-" * 65)

    for emp in school.employees:
        # Поліморфізм. Метод calculate_salary() спрацює по-різному для Вчителя, Директора та Охоронця
        salary: float = emp.calculate_salary()

        full_name: str = f"{emp.surname} {emp.name} {emp.patronymic}"

        # :,.2f додає коми як розділювачі тисяч і залишає 2 знаки після крапки
        print(f"{emp.role:<12} | {full_name:<35} | {salary:,.2f} грн")

    # 4. Збереження звіту у файл
    print("-" * 65)
    print("\n💾 Збереження звіту...")

    try:
        report_file: str = "salary_report.csv"
        # Виклик методу збереження, який ми описали в school_logic.py
        saved_name: str = school.save_salaries_report(report_file)
        print(f"✅ Звіт успішно збережено у файл: {saved_name}")
    except Exception as e:
        print(f"❌ Не вдалося зберегти звіт: {e}")

    print("\nРобота завершена. Дякую!")

# ця умова перевіряє, чи запущено файл напряму, чи імпортовано як модуль
if __name__ == "__main__":
    main()