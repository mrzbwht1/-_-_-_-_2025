import csv
from typing import List, Optional, Tuple # потрібні для класів

# Цей файл містить всю логіку та класи (ООП), які використані для виконання цього проєкту

# ЧАСТИНА 1: УЧНІ (Для Сценарію 1)
class Student:
    """
    Клас, що описує сутність Учня.
    """

    def __init__(self, surname: str, name: str, patronymic: str, # __init__ -  конструктор, який надає початкових значень об'єкту
                 birth_year: int, gender: str, avg_grade: float):
        self.surname = surname # self вказує на конкретний екземпляр класу
        self.name = name
        self.patronymic = patronymic
        self.birth_year = int(birth_year)  # приводимо до int, прості тайп-хінтси
        self.gender = gender
        self.avg_grade = float(avg_grade) # явно приводимо до float


class SchoolClass:
    """
    Клас, що описує навчальний клас (наприклад, 10-А)
    Він містить список об'єктів Student
    """

    def __init__(self, parallel: int, vertical: str):
        self.parallel = int(parallel)
        self.vertical = vertical
        self.students: List[Student] = [] # тут буде список об'єктів Student

    def add_student(self, student: Student) -> None:
        """Метод додавання учня в список класу"""
        self.students.append(student)

    def get_name(self) -> str:
        """Повертає форматовану назву класу, наприклад '10-А'"""
        return f"{self.parallel}-{self.vertical}"

# ЧАСТИНА 2: ПРАЦІВНИКИ (Для Сценарію 2)

class Employee:
    """
    Батьківський клас  для всіх робітників.
    Тут спільні атрибути для Вчителів, Директора та Охоронця
    """

    def __init__(self, surname: str, name: str, patronymic: str, role: str, base_salary: float):
        self.surname = surname
        self.name = name
        self.patronymic = patronymic
        self.role = role
        self.base_salary = float(base_salary)

    def calculate_salary(self) -> float:
        """
        Базовий метод розрахунку зарплати.
        Ми його перевизначимо (Overriding) у дочірніх класах, тобто поліморфізм
        """
        return self.base_salary

    def get_info(self) -> str:
        return f"{self.role}: {self.surname} {self.name} {self.patronymic}" # повертає рядок з інформацією про співробітника


class Teacher(Employee):
    """
    Клас Вчителя. Має унікальний атрибут - предмет (subject) та педагогічний стаж (ped_exp).
    """

    def __init__(self, surname: str, name: str, patronymic: str, subject: str, ped_exp: int):
        super().__init__(surname, name, patronymic, "Вчитель", 12000.0) # super() викликає ініціалізацію батьківського класу, аби не дублювати код
        self.subject = subject
        self.ped_exp = int(ped_exp)

    def calculate_salary(self) -> float:
        bonus = self.base_salary * (self.ped_exp / 30) # Припускаємо, 30 років = 100% надбавки до бази, як приклад
        return self.base_salary + bonus # формула: база + надбавка за стаж

    def get_info(self) -> str:
        return f" Вчитель ({self.subject}): {self.surname} {self.name} {self.patronymic}"


class Director(Employee):
    """
    Клас Директора, унікальні атрибути: стаж педагогічний та стаж керівний
    """

    def __init__(self, surname: str, name: str, patronymic: str, ped_exp: int, man_exp: int):
        super().__init__(surname, name, patronymic, "Директор", 15000.0)
        self.ped_exp = int(ped_exp)
        self.man_exp = int(man_exp)

    def calculate_salary(self) -> float: # формула для директора: база + % за пед.стаж + фіксована сума за рік керування
        ped_bonus = self.base_salary * (self.ped_exp / 50)
        man_bonus = self.man_exp * 500
        return self.base_salary + ped_bonus + man_bonus

    def get_info(self) -> str:
        return f" Директор: {self.surname} {self.name} {self.patronymic}"


class Guard(Employee):
    """
    Клас Охоронця, унікальний атрибут: загальний стаж
    """

    def __init__(self, surname: str, name: str, patronymic: str, total_exp: int):
        super().__init__(surname, name, patronymic, "Охоронець", 11000.0)
        self.total_exp = int(total_exp)

    def calculate_salary(self) -> float:
        return self.base_salary + (self.total_exp * 250) # охоронець отримує надбавку за кожен рік роботи

    def get_info(self) -> str:
        return f"🛡️ Охоронець: {self.surname} {self.name} {self.patronymic}"

# ЧАСТИНА 3: Школа (головний клас)

class School:
    """
    Клас, що керує всіма даними школи.
    """

    def __init__(self): # ззберігаємо списки об'єктів класів та співробітників
        self.classes: List[SchoolClass] = []
        self.employees: List[Employee] = []

    # Методи для роботи з учнями
    def find_or_create_class(self, parallel: int, vertical: str) -> SchoolClass:
        """він шукає існуючий клас або створює новий, якщо такого немає"""
        for c in self.classes:
            if c.parallel == int(parallel) and c.vertical == vertical:
                return c
        # якщо не знаходить то цикл завершается, і створюємо новий
        new_class = SchoolClass(parallel, vertical)
        self.classes.append(new_class)
        return new_class

    def load_students(self, file_lines: List[str]) -> None:
        """
        перетворюємо текст із файлу CSV на реальні об'єкти в коді (парсинг)
        використовуємо csv.DictReader для зручності роботи зі словниками
        """
        reader = csv.DictReader(file_lines)
        for row in reader:
            # Створення об'єкта Student
            student = Student(
                row['Surname'], row['Name'], row['Patronymic'],
                int(row['BirthYear']), row['Gender'], float(row['AverageGrade'])
            )
            # Знаходимо потрібний клас і додаємо туди учня
            school_class = self.find_or_create_class(int(row['Parallel']), row['Vertical'])
            school_class.add_student(student)

    # Методи для роботи з працівниками
    def load_employees(self, file_lines: List[str]) -> None:
        """
        Завантаження працівників.
        Тут реалізована логіка - від поля 'Role' створюється
        об'єкт відповідного класу (Director, Teacher, Guard).
        """
        reader = csv.DictReader(file_lines)
        for row in reader:
            role = row['Role']

            # безпечна конвертація рядків у числа (якщо дані порожні - ставимо 0)
            ped_exp = int(row['PedExp']) if row.get('PedExp') and row['PedExp'].isdigit() else 0
            man_exp = int(row['ManExp']) if row.get('ManExp') and row['ManExp'].isdigit() else 0
            tot_exp = int(row['TotalExp']) if row.get('TotalExp') and row['TotalExp'].isdigit() else 0

            # поліморфне створення об'єктів
            if role == 'Директор':
                emp = Director(row['Surname'], row['Name'], row['Patronymic'], ped_exp, man_exp)
            elif role == 'Вчитель':
                emp = Teacher(row['Surname'], row['Name'], row['Patronymic'], row['Subject'], ped_exp)
            elif role == 'Охоронець':
                emp = Guard(row['Surname'], row['Name'], row['Patronymic'], tot_exp)
            else:
                # Fallback для невідомих ролей
                emp = Employee(row['Surname'], row['Name'], row['Patronymic'], role, 10000.0)

            self.employees.append(emp)

    def save_salaries_report(self, filename: str = "salary_report.csv") -> str:
        """
        Зберігає звіт по зарплатах у CSV файл
        """
        with open(filename, mode='w', newline='', encoding='utf-8') as f:
            writer = csv.writer(f)
            # Заголовки таблиці
            writer.writerow(["Role", "Full Name", "Base Salary", "Calculated Salary"])

            for emp in self.employees:
                full_name = f"{emp.surname} {emp.name} {emp.patronymic}"
                # emp.calculate_salary() викличе метод відповідного підкласу (поліморфізм)
                salary = emp.calculate_salary()
                # форматуємо float до 2 знаків після коми
                writer.writerow([emp.role, full_name, emp.base_salary, f"{salary:.2f}"])
        return filename

    # Статистичні та допоміжні методи
    def get_total_students(self) -> int:
        """Рахує загальну кількість учнів у всіх класах"""
        count = 0
        for c in self.classes:
            count += len(c.students)
        return count

    def get_gender_stats(self) -> Tuple[int, int]:
        """Повертає кортеж (кількість хлопців і кількість дівчат)"""
        boys = 0
        girls = 0
        for c in self.classes:
            for s in c.students:
                if s.gender == 'Ч':
                    boys += 1
                elif s.gender == 'Ж':
                    girls += 1
        return boys, girls

    def transfer_year(self) -> None:
        """
        Переводить школу на наступний рік:
        - 11-ті класи випускаються (видаляються)
        - Інші класи збільшують паралель на 1 (9-А -> 10-А)
        """
        new_classes = []
        for c in self.classes:
            if c.parallel == 11:
                continue  # Пропускаємо випускників (continue переходить до наступної ітерації)
            c.parallel += 1
            new_classes.append(c)
        self.classes = new_classes

        # Сортуємо класи: спочатку за паралеллю, а потім за буквою. Використовуємо lambda для сортування
        self.classes.sort(key=lambda x: (x.parallel, x.vertical))