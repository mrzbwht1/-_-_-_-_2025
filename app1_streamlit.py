import streamlit as st
import matplotlib.pyplot as plt
from typing import Dict, List, Any  # імпортуємо типи для тайп-хінтсів
from school_logic import School, Employee  # імпортуємо класи, додав Employee для type hints

# ФАЙЛ: app1_streamlit.py (Сценарій 1)

# Налаштування сторінки стрімліт
st.set_page_config(page_title="Шкільна система", layout="wide")
st.title("🏫 Система керування школою")

# Робота зі станом

# Взагалі Streamlit перезапускає код при кожній взаємодії
# тож щоб дані про школу не зникали після натискання кнопок, ми зберігаємо їх у st.session_state
if 'school' not in st.session_state:
    st.session_state.school = None

# Сайдбар
st.sidebar.header("📂 Завантаження даних")

# "інпути" для завантаження файлів, повертають об'єкти
file_students = st.sidebar.file_uploader("1. students_data.csv", type=["csv"], key="s")
file_workers = st.sidebar.file_uploader("2. workers_data.csv", type=["csv"], key="w")

# Логіка завантаження
if file_students and file_workers:
    # Перевіряємо, чи об'єкт школи ще не створено в сесії
    if st.session_state.school is None:
        try:
            # створюємо екземпляр класу School
            school: School = School()

            students_content: List[str] = file_students.getvalue().decode("utf-8").splitlines()
            workers_content: List[str] = file_workers.getvalue().decode("utf-8").splitlines()

            # передаємо підготовлені списки рядків у логіку (метод класу School)
            school.load_students(students_content)
            school.load_employees(workers_content)

            # зберігаємо готовий об'єкт у стан сесії
            st.session_state.school = school
            st.sidebar.success("✅ Дані успішно завантажено!")
        except Exception as e:
            # вивід помилки про-всяк випадок
            st.sidebar.error(f"Помилка при обробці файлів: {e}")

# Основна частина
# вона відображається тільки якщо об'єкт школи існує в сесії
if st.session_state.school:
    school: School = st.session_state.school

    # Розділювач
    st.sidebar.markdown("---")
    st.sidebar.header("⚙️ Керування")

    # Кнопка - якщо натиснута, то повертає True.
    if st.sidebar.button("🎓 Перевести рік вперед"):
        school.transfer_year()  # виклик метод логіки
        st.rerun()  # примусове перезавантаження сторінки, шоб оновити дані на екрані

    # Вкладки
    tab1, tab2 = st.tabs(["📊 Учні (Сценарій 1)", "👥 Колектив (Інфо)"])

    # ВКЛАДКА 1: Учні
    with tab1:
        st.header("Статистика успішності")

        # Виклик методів класу School
        total: int = school.get_total_students()
        # Розпакування кортежу
        boys, girls = school.get_gender_stats()

        # Розрахунок відсотків
        perc_boys = (boys / total * 100) if total > 0 else 0
        perc_girls = (girls / total * 100) if total > 0 else 0

        # Використання колонок для діаграм
        c1, c2, c3 = st.columns(3)
        c1.metric("Всього учнів", total)
        c2.metric("Хлопців", f"{boys} ({perc_boys:.1f}%)") # відображення відсотків у метрику
        c3.metric("Дівчат", f"{girls} ({perc_girls:.1f}%)")

        if school.classes:
            st.divider()

            # Лямбда для пошуку максимуму/мінімуму.
            max_class = max(school.classes, key=lambda c: len(c.students)) # означає "порівнюй класи за кількістю студентів у них"
            min_class = min(school.classes, key=lambda c: len(c.students))
            avg_students: float = total / len(school.classes)

            st.info(f"📏 Середня наповнюваність: **{avg_students:.1f}** | "
                    f"⬆️ Найбільший: **{max_class.get_name()}** | "
                    f"⬇️ Найменший: **{min_class.get_name()}**")

            # ГРАФІКИ
            st.subheader("📈 Візуалізація")

            # 4 вкладки
            g_tab1, g_tab2, g_tab3, g_tab4 = st.tabs([
                "По паралелях",
                "Оцінки (Scatter)",
                "По вертикалях (Середнє)",
                "Роки народження (Line)"
            ])

            with g_tab1:
                # Графік 1: Стовпчикова діаграма
                parallels: Dict[int, int] = {} # Підготовка даних: словник {номер_паралелі: кількість_учнів}
                for c in school.classes:
                    # get(key, 0) повертає значення або 0, якщо ключа немає
                    parallels[c.parallel] = parallels.get(c.parallel, 0) + len(c.students)

                # Створення фігури та осей
                fig, ax = plt.subplots()
                ax.bar(parallels.keys(), parallels.values(), color='skyblue')

                # налаштування вигляду
                ax.set_xlabel("Паралель")
                ax.set_ylabel("Кількість учнів")
                ax.set_xticks(list(parallels.keys()))  # шоб підписи були цілими числами

                st.pyplot(fig) # вивід графіка в Streamlit

            with g_tab2:
                # Графік 2: Точкова діаграма - оцінює розподіл оцінок по класах
                x_boys: List[int] = []
                y_boys: List[float] = []
                x_girls: List[int] = []
                y_girls: List[float] = []

                for c in school.classes: # Збираємо дані в циклі
                    for s in c.students:
                        if s.gender == 'Ч':
                            x_boys.append(c.parallel)
                            y_boys.append(s.avg_grade)
                        else:
                            x_girls.append(c.parallel)
                            y_girls.append(s.avg_grade)

                fig2, ax2 = plt.subplots()
                # малюємо дві серії даних на одних осях, для хлопців і дівчат
                ax2.scatter(x_boys, y_boys, c='blue', alpha=0.6, label='Хлопці', edgecolors='white', s=60)
                ax2.scatter(x_girls, y_girls, c='red', alpha=0.6, label='Дівчата', edgecolors='white', s=60)

                ax2.set_xlabel("Клас")
                ax2.set_ylabel("Середня оцінка")
                ax2.set_xticks(sorted(list(set(x_boys + x_girls))))  # унікальні значення паралелей (класів)
                ax2.legend()  # легенда до діаграми
                ax2.grid(True, linestyle='--', alpha=0.5)  # сітка, щоб легше читалося
                st.pyplot(fig2)

            # Графік 3: Середня кількість по вертикалях
            with g_tab3:
                # збираємо дані: словник списків {'А': [30, 25], 'Б': [20]}
                vertical_counts: Dict[str, List[int]] = {}
                for c in school.classes:
                    if c.vertical not in vertical_counts:
                        vertical_counts[c.vertical] = []
                    vertical_counts[c.vertical].append(len(c.students))

                # рахуємо середнє для кожної літери
                avg_verticals = {v: sum(counts)/len(counts) for v, counts in vertical_counts.items()}

                fig3, ax3 = plt.subplots()
                # сортуємо за алфавітом
                sorted_keys = sorted(avg_verticals.keys())
                sorted_vals = [avg_verticals[k] for k in sorted_keys]

                ax3.bar(sorted_keys, sorted_vals, color='lightgreen')
                ax3.set_xlabel("Вертикаль (Літера класу)")
                ax3.set_ylabel("Середня кількість учнів")
                st.pyplot(fig3)

            # Графік 4: Лінійний графік років народження
            with g_tab4:
                birth_years: Dict[int, int] = {}
                for c in school.classes:
                    for s in c.students:
                        birth_years[s.birth_year] = birth_years.get(s.birth_year, 0) + 1

                # сортуємо роки для правильної побудови
                sorted_years = sorted(birth_years.keys())
                counts = [birth_years[y] for y in sorted_years]

                fig4, ax4 = plt.subplots()
                # Лінійний графік
                ax4.plot(sorted_years, counts, marker='o', linestyle='-', color='purple')
                ax4.set_xlabel("Рік народження")
                ax4.set_ylabel("Кількість учнів")
                ax4.grid(True)
                # робимо підписи років цілими числами
                ax4.set_xticks(sorted_years)
                st.pyplot(fig4)

        else:
            st.warning("У школі порожньо (можливо, всі вже випустилися).") # попередження, коли закінчилися класи для випуску

    # ВКЛАДКА 2: Працівники
    with tab2:
        st.header("Наш педагогічний колектив") # заголовок

        st.info("💡 Увага! Розрахунок зарплат (Сценарій 2) виконується через "
                "консольну програму: `app2_console.py`.")

        if school.employees:
            def sort_key(emp: Employee) -> int: # Функція для сортування, i Type Hint для аргументу
                """Визначає пріоритет відображення: Директор -> Вчитель -> Інші"""
                if emp.role == 'Директор': return 0
                if emp.role == 'Вчитель': return 1
                return 2

            # сортування списку об'єктів за ключем
            sorted_emps = sorted(school.employees, key=sort_key)

            for emp in sorted_emps:
                # emp.get_info() спрацює по різному для різних класів. Поліморфізм
                if emp.role == 'Директор':
                    st.success(emp.get_info())
                elif emp.role == 'Охоронець':
                    st.warning(emp.get_info())
                else:
                    st.info(emp.get_info())
        else:
            st.warning("Схоже, нікого не найняли.")