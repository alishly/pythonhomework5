
from tkinter import *
from tkinter.font import *
import sqlite3
from datetime import date, datetime

months = [
    "Январь", "Февраль", "Март", "Апрель",
    "Май", "Июнь", "Июль", "Август",
    "Сентябрь", "Октябрь", "Ноябрь", "Декабрь"
]

weekdays = [
    "Понедельник", "Вторник", "Среда", "Четверг",
    "Пятница", "Суббота", "Воскресенье"
]

db = sqlite3.connect("events.db")
cur = db.cursor()
cur.execute("""
CREATE TABLE IF NOT EXISTS events (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    event_date TEXT,
    event_name TEXT
)
""")
db.commit()
db.close()


def add_window():
    new = Toplevel(root)
    new.geometry("400x300")
    new.title("Добавление события")
    new.focus_set()

    Label(new, text="Название события").place(x=30, y=40)
    name_entry = Entry(new, width=35)
    name_entry.place(x=30, y=70)

    Label(new, text="Дата события (ДД.ММ.ГГГГ)").place(x=30, y=110)
    date_entry = Entry(new, width=35)
    date_entry.place(x=30, y=140)

    result = Label(new, text="")
    result.place(x=30, y=190)

    def save_event():
        name = name_entry.get()
        event_date = date_entry.get()

        if name == "" or event_date == "":
            result.config(text="Заполните все поля")
            return

        try:
            d = datetime.strptime(event_date, "%d.%m.%Y")
        except ValueError:
            result.config(text="Неверный формат даты")
            return

        db = sqlite3.connect("events.db")
        cur = db.cursor()
        cur.execute(
            "INSERT INTO events (event_date, event_name) VALUES (?, ?)",
            (d.strftime("%Y-%m-%d"), name)
        )
        db.commit()
        db.close()

        result.config(text="Событие добавлено")

    Button(new, text="Сохранить", command=save_event).place(x=30, y=230)
    Button(new, text="Назад", command=new.destroy).place(x=180, y=230)


def view_window():
    new = Toplevel(root)
    new.geometry("750x500")
    new.title("Просмотр событий")
    new.focus_set()

    top_frame = Frame(new, width=750, height=70)
    top_frame.place(x=0, y=0)

    today = date.today()
    today_text = weekdays[today.weekday()]

    Label(
        top_frame,
        text=f"Сегодня: {today.strftime('%d.%m.%Y')} — {today_text}",
        font=("Arial", 14, "bold")
    ).place(x=150, y=20)

    left_frame = Frame(new, width=220, height=330, bg="lightgray")
    left_frame.place(x=10, y=80)

    right_frame = Frame(new, width=500, height=330, bg="white")
    right_frame.place(x=240, y=80)

    bottom_frame = Frame(new, width=750, height=70)
    bottom_frame.place(x=0, y=420)

    Label(left_frame, text="Год").place(x=20, y=30)

    year_entry = Entry(left_frame, width=20)
    year_entry.place(x=20, y=60)
    year_entry.insert(0, str(today.year))

    Label(left_frame, text="Месяц").place(x=20, y=110)

    month_var = StringVar()
    month_var.set(months[today.month - 1])

    month_list = OptionMenu(left_frame, month_var, *months)
    month_list.place(x=20, y=140)

    events_label = Label(
        right_frame,
        text="Выберите год и месяц",
        bg="white",
        justify=LEFT,
        anchor="nw",
        wraplength=460
    )
    events_label.place(x=15, y=15)

    def show_events():
        try:
            year = int(year_entry.get())
            month = months.index(month_var.get()) + 1
            date(year, month, 1)
        except ValueError:
            events_label.config(text="Введите правильный год")
            return

        db = sqlite3.connect("events.db")
        cur = db.cursor()

        cur.execute(
            """
            SELECT event_date, event_name
            FROM events
            WHERE strftime('%Y', event_date) = ?
            AND strftime('%m', event_date) = ?
            ORDER BY event_date
            """,
            (str(year), f"{month:02d}")
        )

        events = cur.fetchall()
        db.close()

        if len(events) == 0:
            events_label.config(text="Событий нет")
            return

        result = ""

        for event in events:
            event_date = datetime.strptime(event[0], "%Y-%m-%d").date()
            event_name = event[1]

            weekday = weekdays[event_date.weekday()]
            difference = (event_date - today).days

            if difference > 0:
                status = f"Осталось дней: {difference}"
            elif difference < 0:
                status = f"Прошло дней: {-difference}"
            else:
                status = "Сегодня"

            result += (
                f"Название: {event_name}\n"
                f"Дата: {event_date.strftime('%d.%m.%Y')}\n"
                f"День недели: {weekday}\n"
                f"{status}\n\n"
            )

        events_label.config(text=result)

    Button(
        bottom_frame,
        text="Просмотр",
        width=15,
        command=show_events
    ).place(x=230, y=15)

    Button(
        bottom_frame,
        text="Назад",
        width=15,
        command=new.destroy
    ).place(x=400, y=15)


root = Tk()
root.geometry("600x450")
root.title("Календарь событий")
root.configure(bg="lightblue")

title_font = Font(family="Arial", size=20, weight="bold")

Label(
    root,
    text="Календарь событий",
    font=title_font,
    bg="lightblue"
).place(x=150, y=40)

try:
    logo = PhotoImage(file="logo.gif")
    Label(root, image=logo, bg="lightblue").place(x=240, y=100)
except:
    Label(root, text="Календарь", bg="lightblue").place(x=250, y=150)

Button(
    root,
    text="Добавить событие",
    width=25,
    command=add_window
).place(x=190, y=280)

Button(
    root,
    text="Просмотр событий",
    width=25,
    command=view_window
).place(x=190, y=330)

root.mainloop()
