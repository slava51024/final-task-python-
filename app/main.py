

import json
import os
import random
import time
import threading
from datetime import datetime
from tkinter import *
from tkinter import ttk, messagebox, scrolledtext, font




class Database:
    """Класс для работы с JSON базой данных"""
    
    def __init__(self, filename="data.json"):
        self.filename = filename
        self.data = None
        self.load_data()
    
    def load_data(self):
        """Загружает данные из JSON файла"""
        if not os.path.exists(self.filename):
            self.create_default_data()
        try:
            with open(self.filename, 'r', encoding='utf-8') as f:
                self.data = json.load(f)
        except json.JSONDecodeError:
            self.create_default_data()
    
    def create_default_data(self):
        """Создаёт данные по умолчанию с указанными станциями"""
        
        
        line1_stations = [
            "Угольная",
            "Весенняя",
            "Садгород",
            "Спутник",
            "Океанская",
            "Санаторная",
            "Седанка",
            "Чайка",
            "Вторая Речка",
            "Моргородок",
            "Первая Речка",
            "Владивосток"
        ]
        
        
        line2_stations = [
            "Вторая Речка",
            "Моргородок",
            "Рабочая-3",
            "Гайдамак",
            "Мальцевская",
            "Мыс Чуркин"
        ]
        
        self.data = {
            "lines": {
                "line_1": {
                    "name": "Угольная - Владивосток",
                    "stations": line1_stations,
                    "trains": []
                },
                "line_2": {
                    "name": "Вторая Речка - Мыс Чуркин",
                    "stations": line2_stations,
                    "trains": []
                }
            },
            "settings": {
                "update_interval": 3,
                "auto_update": True,
                "simulation_speed": 1.0
            },
            "statistics": {
                "total_updates": 0,
                "last_reset": datetime.now().strftime("%Y-%m-%d %H:%M:%S")
            }
        }
        
        
        for i in range(1, 21):
            train = {
                "id": f"L1_{i:03d}",
                "line": "line_1",
                "current_station_index": random.randint(0, len(line1_stations) - 1),
                "direction": random.choice([-1, 1]),
                "status": "moving",
                "delay": random.randint(0, 15),
                "last_update": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
                "total_trips": random.randint(100, 5000),
                "capacity": 200,
                "current_passengers": random.randint(20, 180)
            }
            self.data["lines"]["line_1"]["trains"].append(train)
        
        
        for i in range(1, 16):
            train = {
                "id": f"L2_{i:03d}",
                "line": "line_2",
                "current_station_index": random.randint(0, len(line2_stations) - 1),
                "direction": random.choice([-1, 1]),
                "status": "moving",
                "delay": random.randint(0, 10),
                "last_update": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
                "total_trips": random.randint(50, 3000),
                "capacity": 150,
                "current_passengers": random.randint(10, 140)
            }
            self.data["lines"]["line_2"]["trains"].append(train)
        
        self.save_data()
    
    def save_data(self):
        """Сохраняет данные в JSON файл"""
        with open(self.filename, 'w', encoding='utf-8') as f:
            json.dump(self.data, f, ensure_ascii=False, indent=4)
    
    def get_lines(self):
        """Возвращает список линий"""
        return self.data["lines"]
    
    def get_line_stations(self, line_id):
        """Возвращает список станций линии"""
        return self.data["lines"][line_id]["stations"]
    
    def get_train_position(self, line_id, train_id):
        """Возвращает позицию конкретной электрички"""
        for train in self.data["lines"][line_id]["trains"]:
            if train["id"] == train_id:
                stations = self.data["lines"][line_id]["stations"]
                return {
                    "train_id": train["id"],
                    "station": stations[train["current_station_index"]],
                    "station_index": train["current_station_index"],
                    "direction": "в сторону Владивостока" if train["direction"] == 1 else "в сторону Угольной",
                    "status": train["status"],
                    "delay": train["delay"],
                    "passengers": train["current_passengers"],
                    "capacity": train["capacity"]
                }
        return None
    
    def get_trains_at_station(self, line_id, station_name):
        """Возвращает все электрички на указанной станции"""
        stations = self.data["lines"][line_id]["stations"]
        if station_name not in stations:
            return []
        
        station_index = stations.index(station_name)
        
        trains_at_station = []
        for train in self.data["lines"][line_id]["trains"]:
            if train["current_station_index"] == station_index:
                direction_text = "→" if train["direction"] == 1 else "←"
                trains_at_station.append({
                    "id": train["id"],
                    "direction": direction_text,
                    "direction_full": "в сторону Владивостока" if train["direction"] == 1 else "в сторону Угольной",
                    "delay": train["delay"],
                    "status": train["status"],
                    "passengers": train["current_passengers"],
                    "capacity": train["capacity"],
                    "load_percent": int(train["current_passengers"] / train["capacity"] * 100)
                })
        return trains_at_station
    
    def get_all_trains_status(self, line_id):
        """Возвращает статус всех электричек на линии"""
        result = []
        stations = self.data["lines"][line_id]["stations"]
        line_name = self.data["lines"][line_id]["name"]
        
        for train in self.data["lines"][line_id]["trains"]:
            direction_arrow = "→" if train["direction"] == 1 else "←"
            result.append({
                "id": train["id"],
                "station": stations[train["current_station_index"]],
                "station_index": train["current_station_index"],
                "direction": direction_arrow,
                "direction_full": "в сторону Владивостока" if train["direction"] == 1 else "в сторону Угольной",
                "delay": train["delay"],
                "status": train["status"],
                "passengers": train["current_passengers"],
                "capacity": train["capacity"],
                "line_name": line_name
            })
        return result
    
    def update_all_trains(self):
        """Обновляет позиции всех электричек (симуляция движения)"""
        for line_id, line_data in self.data["lines"].items():
            stations_count = len(line_data["stations"])
            for train in line_data["trains"]:
                if train["status"] == "moving":
                    
                    move_probability = random.random()
                    
                    if move_probability < 0.85:  
                        new_index = train["current_station_index"] + train["direction"]
                        
                        
                        if new_index < 0:
                            new_index = 0
                            train["direction"] = 1
                            train["total_trips"] += 1
                        elif new_index >= stations_count:
                            new_index = stations_count - 1
                            train["direction"] = -1
                            train["total_trips"] += 1
                        else:
                            train["current_station_index"] = new_index
                    
                    
                    if random.random() < 0.15 and train["delay"] < 25:
                        train["delay"] += random.randint(1, 3)
                    elif train["delay"] > 0 and random.random() < 0.3:
                        train["delay"] = max(0, train["delay"] - 1)
                    
                    
                    if random.random() < 0.4:
                        change = random.randint(-15, 25)
                        train["current_passengers"] = max(10, min(train["capacity"], 
                                                              train["current_passengers"] + change))
                    
                    train["last_update"] = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        
        self.data["statistics"]["total_updates"] += 1
        self.save_data()
    
    def get_line_statistics(self, line_id):
        """Получает статистику по линии"""
        trains = self.data["lines"][line_id]["trains"]
        if not trains:
            return {}
        
        delays = [t["delay"] for t in trains]
        passengers = [t["current_passengers"] for t in trains]
        
        return {
            "total_trains": len(trains),
            "avg_delay": sum(delays) / len(delays),
            "max_delay": max(delays),
            "delayed_trains": sum(1 for d in delays if d > 5),
            "total_passengers": sum(passengers),
            "avg_passengers": sum(passengers) / len(passengers),
            "total_trips": sum(t["total_trips"] for t in trains)
        }



class TrainTrackerApp:
    """Главное окно приложения для отслеживания электричек"""
    
    def __init__(self, root):
        self.root = root
        self.root.title("Электрички ДВЖД - Система мониторинга движения")
        self.root.geometry("1400x800")
        self.root.configure(bg="#e8f4f8")
        
        
        self.db = Database()
        
        
        self.current_line = StringVar(value="line_1")
        self.update_thread_running = True
        self.auto_update = BooleanVar(value=self.db.data["settings"]["auto_update"])
        self.current_station = None
        
        
        self.colors = {
            "bg": "#e8f4f8",
            "header": "#1a5276",
            "header_light": "#2980b9",
            "button": "#3498db",
            "button_hover": "#2471a3",
            "success": "#27ae60",
            "warning": "#f39c12",
            "danger": "#e74c3c",
            "info": "#5dade2",
            "light_bg": "#ffffff",
            "text_dark": "#2c3e50",
            "text_light": "#ecf0f1",
            "border": "#bdc3c7",
            "station_odd": "#f8f9fa",
            "station_even": "#eaf2f8"
        }
        
        
        self.fonts = {
            "title": font.Font(family="Segoe UI", size=16, weight="bold"),
            "subtitle": font.Font(family="Segoe UI", size=12, weight="bold"),
            "normal": font.Font(family="Segoe UI", size=10),
            "small": font.Font(family="Segoe UI", size=9),
            "mono": font.Font(family="Consolas", size=10)
        }
        
        
        self.setup_ui()
        
        
        self.start_update_thread()
        
        
        self.refresh_display()
    
    def setup_ui(self):
        """Создание всех элементов интерфейса"""
        
        self.create_header()
        
        
        self.create_main_area()
        
        
        self.create_status_bar()
    
    def create_header(self):
        """Создание верхней панели"""
        header_frame = Frame(self.root, bg=self.colors["header"], height=100)
        header_frame.pack(fill=X, pady=(0, 10))
        header_frame.pack_propagate(False)
        
        
        title_label = Label(
            header_frame,
            text="🚆 Система мониторинга пригородных электропоездов ДВЖД",
            font=self.fonts["title"],
            bg=self.colors["header"],
            fg=self.colors["text_light"]
        )
        title_label.pack(pady=(15, 5))
        
        
        subtitle_label = Label(
            header_frame,
            text="Реальное время | Отслеживание движения | Информация о задержках",
            font=self.fonts["small"],
            bg=self.colors["header"],
            fg="#b3d4f0"
        )
        subtitle_label.pack()
        
        
        line_selector_frame = Frame(self.root, bg=self.colors["bg"])
        line_selector_frame.pack(fill=X, padx=20, pady=(0, 10))
        
        Label(
            line_selector_frame,
            text="Выберите железнодорожную линию:",
            font=self.fonts["subtitle"],
            bg=self.colors["bg"],
            fg=self.colors["text_dark"]
        ).pack(side=LEFT, padx=5)
        
        
        lines = self.db.get_lines()
        
        line_frame = Frame(line_selector_frame, bg=self.colors["bg"])
        line_frame.pack(side=LEFT, padx=20)
        
        for line_id, line_data in lines.items():
            btn = Button(
                line_frame,
                text=f"🚂 {line_data['name']}",
                font=self.fonts["normal"],
                bg=self.colors["header_light"],
                fg="white",
                padx=15,
                pady=5,
                relief=RAISED,
                command=lambda lid=line_id: self.switch_line(lid)
            )
            btn.pack(side=LEFT, padx=5)
            self.current_line_btn = btn
        
        
        control_frame = Frame(line_selector_frame, bg=self.colors["bg"])
        control_frame.pack(side=RIGHT)
        
        self.refresh_btn = Button(
            control_frame,
            text="🔄 Обновить",
            font=self.fonts["normal"],
            bg=self.colors["button"],
            fg="white",
            padx=10,
            pady=5,
            command=self.refresh_display
        )
        self.refresh_btn.pack(side=LEFT, padx=5)
        
        self.auto_update_cb = Checkbutton(
            control_frame,
            text="Автообновление",
            variable=self.auto_update,
            command=self.toggle_auto_update,
            bg=self.colors["bg"],
            font=self.fonts["normal"]
        )
        self.auto_update_cb.pack(side=LEFT, padx=10)
    
    def create_main_area(self):
        """Создание основной области с тремя колонками"""
        main_paned = PanedWindow(self.root, orient=HORIZONTAL, bg=self.colors["bg"], 
                                  sashrelief=RAISED, sashwidth=5)
        main_paned.pack(fill=BOTH, expand=True, padx=10, pady=5)
        
        
        self.create_stations_panel(main_paned)
        
        
        self.create_detail_panel(main_paned)
        
        
        self.create_trains_list_panel(main_paned)
    
    def create_stations_panel(self, parent):
        """Левая панель со списком станций"""
        panel = LabelFrame(parent, text="📍 СТАНЦИИ ЛИНИИ", font=self.fonts["subtitle"],
                          bg=self.colors["light_bg"], fg=self.colors["header"], padx=5, pady=5)
        parent.add(panel, width=280)
        
        
        canvas_frame = Frame(panel, bg=self.colors["light_bg"])
        canvas_frame.pack(fill=BOTH, expand=True)
        
        canvas = Canvas(canvas_frame, bg=self.colors["light_bg"], highlightthickness=0)
        scrollbar = Scrollbar(canvas_frame, orient=VERTICAL, command=canvas.yview)
        self.stations_container = Frame(canvas, bg=self.colors["light_bg"])
        
        self.stations_container.bind(
            "<Configure>",
            lambda e: canvas.configure(scrollregion=canvas.bbox("all"))
        )
        
        canvas.create_window((0, 0), window=self.stations_container, anchor="nw", width=260)
        canvas.configure(yscrollcommand=scrollbar.set)
        
        canvas.pack(side=LEFT, fill=BOTH, expand=True)
        scrollbar.pack(side=RIGHT, fill=Y)
        
        
        self.station_buttons = {}
    
    def create_detail_panel(self, parent):
        """Центральная панель с детальной информацией о станции"""
        panel = LabelFrame(parent, text="ℹ️ ИНФОРМАЦИЯ О СТАНЦИИ", font=self.fonts["subtitle"],
                          bg=self.colors["light_bg"], fg=self.colors["header"], padx=10, pady=10)
        parent.add(panel, width=450)
        
        
        self.station_name_label = Label(
            panel,
            text="Выберите станцию на карте",
            font=("Segoe UI", 14, "bold"),
            fg=self.colors["header"],
            bg=self.colors["light_bg"]
        )
        self.station_name_label.pack(pady=10)
        
        
        ttk.Separator(panel, orient=HORIZONTAL).pack(fill=X, pady=5)
        
        
        stats_frame = Frame(panel, bg=self.colors["light_bg"])
        stats_frame.pack(fill=X, pady=10)
        
        self.trains_count_label = Label(
            stats_frame,
            text="🚆 Электричек на станции: 0",
            font=self.fonts["normal"],
            bg=self.colors["light_bg"],
            fg=self.colors["text_dark"]
        )
        self.trains_count_label.pack(anchor=W, pady=2)
        
        self.delayed_count_label = Label(
            stats_frame,
            text="⏰ С задержкой: 0",
            font=self.fonts["normal"],
            bg=self.colors["light_bg"],
            fg=self.colors["warning"]
        )
        self.delayed_count_label.pack(anchor=W, pady=2)
        
        self.avg_load_label = Label(
            stats_frame,
            text="📊 Средняя загрузка: 0%",
            font=self.fonts["normal"],
            bg=self.colors["light_bg"],
            fg=self.colors["info"]
        )
        self.avg_load_label.pack(anchor=W, pady=2)
        
        
        ttk.Separator(panel, orient=HORIZONTAL).pack(fill=X, pady=10)
        
        
        Label(
            panel,
            text="ЭЛЕКТРИЧКИ В ДАННЫЙ МОМЕНТ:",
            font=self.fonts["subtitle"],
            bg=self.colors["light_bg"],
            fg=self.colors["header"]
        ).pack(anchor=W, pady=(5, 5))
        
        
        self.station_trains_text = scrolledtext.ScrolledText(
            panel,
            height=18,
            width=50,
            font=self.fonts["mono"],
            wrap=WORD,
            bg="#fef9e7",
            fg=self.colors["text_dark"]
        )
        self.station_trains_text.pack(fill=BOTH, expand=True, pady=5)
        
        
        self.station_trains_text.tag_config("delay_high", foreground="#e74c3c")
        self.station_trains_text.tag_config("delay_med", foreground="#f39c12")
        self.station_trains_text.tag_config("delay_low", foreground="#27ae60")
        self.station_trains_text.tag_config("direction_fwd", foreground="#2980b9")
        self.station_trains_text.tag_config("direction_rev", foreground="#8e44ad")
    
    def create_trains_list_panel(self, parent):
        """Правая панель со списком всех электричек"""
        panel = LabelFrame(parent, text="🚆 ВСЕ ЭЛЕКТРИЧКИ НА ЛИНИИ", font=self.fonts["subtitle"],
                          bg=self.colors["light_bg"], fg=self.colors["header"], padx=5, pady=5)
        parent.add(panel, width=450)
        
        
        tree_frame = Frame(panel, bg=self.colors["light_bg"])
        tree_frame.pack(fill=BOTH, expand=True)
        
        
        columns = ("ID", "Станция", "Направление", "Задержка", "Пасс.", "Загрузка")
        self.trains_tree = ttk.Treeview(tree_frame, columns=columns, show="headings", height=22)
        
        
        self.trains_tree.heading("ID", text="№ поезда")
        self.trains_tree.heading("Станция", text="Текущая станция")
        self.trains_tree.heading("Направление", text="Напр.")
        self.trains_tree.heading("Задержка", text="Задержка")
        self.trains_tree.heading("Пасс.", text="Пасс.")
        self.trains_tree.heading("Загрузка", text="Загрузка")
        
        self.trains_tree.column("ID", width=80, anchor="center")
        self.trains_tree.column("Станция", width=130)
        self.trains_tree.column("Направление", width=50, anchor="center")
        self.trains_tree.column("Задержка", width=70, anchor="center")
        self.trains_tree.column("Пасс.", width=60, anchor="center")
        self.trains_tree.column("Загрузка", width=70, anchor="center")
        
        
        style = ttk.Style()
        style.configure("Treeview", font=self.fonts["normal"], rowheight=25)
        style.configure("Treeview.Heading", font=self.fonts["subtitle"])
        
        
        scrollbar = Scrollbar(tree_frame, orient=VERTICAL, command=self.trains_tree.yview)
        self.trains_tree.configure(yscrollcommand=scrollbar.set)
        
        self.trains_tree.pack(side=LEFT, fill=BOTH, expand=True)
        scrollbar.pack(side=RIGHT, fill=Y)
        
        
        btn_frame = Frame(panel, bg=self.colors["light_bg"])
        btn_frame.pack(fill=X, pady=10)
        
        export_btn = Button(
            btn_frame,
            text="📄 Экспорт отчёта",
            command=self.export_report,
            bg=self.colors["success"],
            fg="white",
            font=self.fonts["normal"],
            padx=10
        )
        export_btn.pack(side=LEFT, padx=5)
        
        stats_btn = Button(
            btn_frame,
            text="📊 Статистика линии",
            command=self.show_line_stats,
            bg=self.colors["info"],
            fg="white",
            font=self.fonts["normal"],
            padx=10
        )
        stats_btn.pack(side=LEFT, padx=5)
        
        reset_btn = Button(
            btn_frame,
            text="🔄 Сброс симуляции",
            command=self.reset_simulation,
            bg=self.colors["warning"],
            fg="white",
            font=self.fonts["normal"],
            padx=10
        )
        reset_btn.pack(side=RIGHT, padx=5)
    
    def create_status_bar(self):
        """Создание нижней панели статуса"""
        self.status_bar = Frame(self.root, bg=self.colors["header"], height=35)
        self.status_bar.pack(fill=X, side=BOTTOM)
        
        self.status_label = Label(
            self.status_bar,
            text="✅ Система готова к работе | Мониторинг активен",
            bg=self.colors["header"],
            fg=self.colors["text_light"],
            font=self.fonts["normal"]
        )
        self.status_label.pack(side=LEFT, padx=15)
        
        self.update_info_label = Label(
            self.status_bar,
            text="",
            bg=self.colors["header"],
            fg="#b3d4f0",
            font=self.fonts["small"]
        )
        self.update_info_label.pack(side=LEFT, padx=20)
        
        self.time_label = Label(
            self.status_bar,
            bg=self.colors["header"],
            fg=self.colors["text_light"],
            font=self.fonts["normal"]
        )
        self.time_label.pack(side=RIGHT, padx=15)
        self.update_clock()
    
    def update_clock(self):
        """Обновление часов на панели статуса"""
        current_time = datetime.now().strftime("%d.%m.%Y %H:%M:%S")
        self.time_label.config(text=current_time)
        self.root.after(1000, self.update_clock)
    
    def switch_line(self, line_id):
        """Переключение между линиями"""
        self.current_line.set(line_id)
        self.refresh_display()
    
    def refresh_display(self):
        """Обновление всего интерфейса"""
        line_id = self.current_line.get()
        line_data = self.db.data["lines"][line_id]
        stations = line_data["stations"]
        
        
        self.update_stations_list(stations)
        
        
        self.update_all_trains_list(line_id)
        
        
        trains_count = len(line_data["trains"])
        total_delayed = sum(1 for t in line_data["trains"] if t["delay"] > 5)
        
        self.status_label.config(
            text=f"📍 {line_data['name']} | 🚆 {trains_count} электропоездов | "
                 f"⏰ С задержкой: {total_delayed} | "
                 f"🕐 {datetime.now().strftime('%H:%M:%S')}"
        )
        
        
        if self.current_station and self.current_station in stations:
            self.show_station_info(self.current_station)
    
    def update_stations_list(self, stations):
        """Обновление списка станций с красивыми кнопками"""
        
        for widget in self.stations_container.winfo_children():
            widget.destroy()
        
        self.station_buttons.clear()
        
        
        line_id = self.current_line.get()
        
        for i, station in enumerate(stations):
            
            trains_count = len(self.db.get_trains_at_station(line_id, station))
            
            
            station_frame = Frame(
                self.stations_container,
                bg=self.colors["station_even"] if i % 2 == 0 else self.colors["station_odd"],
                relief=FLAT,
                bd=1
            )
            station_frame.pack(fill=X, pady=1)
            
            
            btn = Button(
                station_frame,
                text=f"🚉  {station}",
                font=self.fonts["normal"],
                bg=self.colors["station_even"] if i % 2 == 0 else self.colors["station_odd"],
                fg=self.colors["text_dark"],
                anchor="w",
                command=lambda s=station: self.show_station_info(s),
                relief=FLAT,
                bd=0,
                padx=10,
                pady=8,
                cursor="hand2"
            )
            btn.pack(side=LEFT, fill=X, expand=True)
            
            
            if trains_count > 0:
                badge = Label(
                    station_frame,
                    text=str(trains_count),
                    font=self.fonts["small"],
                    bg=self.colors["info"] if trains_count > 0 else self.colors["border"],
                    fg="white",
                    padx=5,
                    pady=1,
                    relief=RAISED
                )
                badge.pack(side=RIGHT, padx=5, pady=2)
            
            self.station_buttons[station] = btn
            
            
            btn.bind("<Enter>", lambda e, b=btn: b.configure(bg="#d4e6f1"))
            btn.bind("<Leave>", lambda e, b=btn, i=i: b.configure(
                bg=self.colors["station_even"] if i % 2 == 0 else self.colors["station_odd"]
            ))
    
    def show_station_info(self, station_name):
        """Отображение подробной информации о станции"""
        self.current_station = station_name
        line_id = self.current_line.get()
        trains = self.db.get_trains_at_station(line_id, station_name)
        
        
        self.station_name_label.config(text=f"📍 {station_name}")
        self.trains_count_label.config(text=f"🚆 Электричек на станции: {len(trains)}")
        
        delayed = sum(1 for t in trains if t['delay'] > 5)
        self.delayed_count_label.config(text=f"⏰ С задержкой более 5 мин: {delayed}")
        
        if trains:
            avg_load = sum(t['load_percent'] for t in trains) / len(trains)
            self.avg_load_label.config(text=f"📊 Средняя загрузка: {avg_load:.0f}%")
        else:
            self.avg_load_label.config(text="📊 Средняя загрузка: 0%")
        
        
        self.station_trains_text.delete(1.0, END)
        
        if len(trains) == 0:
            self.station_trains_text.insert(END, "\n" + "="*50 + "\n")
            self.station_trains_text.insert(END, "    🚫 НЕТ ЭЛЕКТРИЧЕК НА ДАННОЙ СТАНЦИИ\n")
            self.station_trains_text.insert(END, "="*50 + "\n")
            self.station_trains_text.insert(END, "\nБлижайшие электрички могут прибыть через:\n")
            self.station_trains_text.insert(END, "  • 5-10 минут (со стороны центра)\n")
            self.station_trains_text.insert(END, "  • 10-15 минут (со стороны области)\n")
        else:
            
            self.station_trains_text.insert(END, "\n" + "─"*55 + "\n")
            self.station_trains_text.insert(END, f"{'№ поезда':<12} {'Напр.':<8} {'Задержка':<12} {'Загрузка':<10}\n")
            self.station_trains_text.insert(END, "─"*55 + "\n")
            
            for train in trains:
                
                delay_tag = "delay_low"
                delay_str = f"{train['delay']} мин"
                if train['delay'] > 10:
                    delay_tag = "delay_high"
                    delay_str = f"🔴 {delay_str}"
                elif train['delay'] > 5:
                    delay_tag = "delay_med"
                    delay_str = f"🟡 {delay_str}"
                else:
                    delay_str = f"🟢 {delay_str}"
                
                
                load_symbol = "█" * (train['load_percent'] // 10)
                load_symbol = load_symbol[:10]
                load_display = f"{train['load_percent']:3d}% [{load_symbol:<10}]"
                
                direction_tag = "direction_fwd" if train['direction'] == "→" else "direction_rev"
                
                
                self.station_trains_text.insert(END, f"{train['id']:<12} ")
                self.station_trains_text.insert(END, f"{train['direction']:<8} ", direction_tag)
                self.station_trains_text.insert(END, f"{delay_str:<12} ", delay_tag)
                self.station_trains_text.insert(END, f"{load_display}\n")
            
            self.station_trains_text.insert(END, "─"*55 + "\n")
            
            
            self.station_trains_text.insert(END, f"\n📊 Статистика по станции:\n")
            self.station_trains_text.insert(END, f"   • Всего поездов сегодня: {len(trains) * random.randint(2, 5)}\n")
            self.station_trains_text.insert(END, f"   • Среднее время стоянки: 1-2 минуты\n")
        
        
        for station, btn in self.station_buttons.items():
            if station == station_name:
                btn.configure(bg=self.colors["info"], fg="white")
            else:
                i = list(self.station_buttons.keys()).index(station)
                btn.configure(
                    bg=self.colors["station_even"] if i % 2 == 0 else self.colors["station_odd"],
                    fg=self.colors["text_dark"]
                )
    
    def update_all_trains_list(self, line_id):
        """Обновление списка всех электричек в TreeView"""
        
        for item in self.trains_tree.get_children():
            self.trains_tree.delete(item)
        
        
        trains = self.db.get_all_trains_status(line_id)
        
        
        for train in trains:
            
            delay_str = f"{train['delay']} мин"
            if train['delay'] > 10:
                delay_str = f"🔴 {delay_str}"
            elif train['delay'] > 5:
                delay_str = f"🟡 {delay_str}"
            else:
                delay_str = f"🟢 {delay_str}"
            
            
            load_percent = int(train['passengers'] / train['capacity'] * 100)
            load_str = f"{load_percent}%"
            
            self.trains_tree.insert("", 0, values=(
                train['id'],
                train['station'],
                train['direction'],
                delay_str,
                f"{train['passengers']}/{train['capacity']}",
                load_str
            ))
            
            
            item_id = self.trains_tree.get_children()[0]
            if train['delay'] > 10:
                self.trains_tree.tag_configure('delayed_high', background='#fadbd8')
                self.trains_tree.item(item_id, tags=('delayed_high',))
            elif train['delay'] > 5:
                self.trains_tree.tag_configure('delayed_med', background='#fdebd0')
                self.trains_tree.item(item_id, tags=('delayed_med',))
    
    def update_trains_simulation(self):
        """Фоновый поток для обновления позиций электричек"""
        while self.update_thread_running:
            if self.auto_update.get():
                self.db.update_all_trains()
                self.root.after(0, self.refresh_display)
                self.root.after(0, self.update_status_info)
            time.sleep(self.db.data["settings"]["update_interval"])
    
    def update_status_info(self):
        """Обновление информационной строки"""
        interval = self.db.data["settings"]["update_interval"]
        updates = self.db.data["statistics"]["total_updates"]
        self.update_info_label.config(text=f"⏱ Интервал: {interval}с | Обновлений: {updates}")
    
    def start_update_thread(self):
        """Запуск потока обновления"""
        self.update_thread = threading.Thread(target=self.update_trains_simulation, daemon=True)
        self.update_thread.start()
    
    def toggle_auto_update(self):
        """Включение/выключение автообновления"""
        self.db.data["settings"]["auto_update"] = self.auto_update.get()
        self.db.save_data()
        status = "включено" if self.auto_update.get() else "выключено"
        messagebox.showinfo("Автообновление", f"Автоматическое обновление {status}")
    
    def export_report(self):
        """Экспорт отчёта о всех электричках"""
        line_id = self.current_line.get()
        line_data = self.db.data["lines"][line_id]
        trains = self.db.get_all_trains_status(line_id)
        stats = self.db.get_line_statistics(line_id)
        
        report = f"""
╔══════════════════════════════════════════════════════════════════════════════╗
║                    ОТЧЁТ О ДВИЖЕНИИ ЭЛЕКТРОПОЕЗДОВ                           ║
╠══════════════════════════════════════════════════════════════════════════════╣
║ Линия: {line_data['name']:<65} ║
║ Дата отчёта: {datetime.now().strftime('%Y-%m-%d %H:%M:%S'):<61} ║
╠══════════════════════════════════════════════════════════════════════════════╣
║                         СТАТИСТИКА ЛИНИИ                                     ║
╠══════════════════════════════════════════════════════════════════════════════╣
║ • Всего электропоездов на линии: {stats.get('total_trains', 0):<48} ║
║ • Средняя задержка: {stats.get('avg_delay', 0):.1f} мин{' ' * 44}║
║ • Максимальная задержка: {stats.get('max_delay', 0)} мин{' ' * 44}║
║ • Поездов с задержкой > 5 мин: {stats.get('delayed_trains', 0):<48} ║
║ • Всего пассажиров в пути: {stats.get('total_passengers', 0):<46} ║
║ • Средняя загрузка: {stats.get('avg_passengers', 0):.0f} пасс.{' ' * 43}║
║ • Совершено рейсов (всего): {stats.get('total_trips', 0):<46} ║
╠══════════════════════════════════════════════════════════════════════════════╣
║                      ТЕКУЩЕЕ РАСПОЛОЖЕНИЕ ПОЕЗДОВ                            ║
╠══════════════════════════════════════════════════════════════════════════════╣
"""
        
        for i, train in enumerate(trains, 1):
            report += f"║ {i:2}. {train['id']:<8} | {train['station']:<18} | {train['direction_full']:<18} | Задержка: {train['delay']:2} мин ║\n"
        
        report += "╚══════════════════════════════════════════════════════════════════════════════╝\n"
        
        
        filename = f"report_{line_data['name'].replace(' ', '_')}_{datetime.now().strftime('%Y%m%d_%H%M%S')}.txt"
        with open(filename, 'w', encoding='utf-8') as f:
            f.write(report)
        
        messagebox.showinfo("Экспорт", f"✅ Отчёт сохранён в файл:\n{filename}")
    
    def show_line_stats(self):
        """Показывает подробную статистику по линии в отдельном окне"""
        line_id = self.current_line.get()
        line_data = self.db.data["lines"][line_id]
        stats = self.db.get_line_statistics(line_id)
        
        stats_window = Toplevel(self.root)
        stats_window.title(f"Статистика - {line_data['name']}")
        stats_window.geometry("500x400")
        stats_window.configure(bg=self.colors["light_bg"])
        
        text_area = scrolledtext.ScrolledText(stats_window, font=self.fonts["mono"], wrap=WORD)
        text_area.pack(fill=BOTH, expand=True, padx=10, pady=10)
        
        stats_text = f"""
╔══════════════════════════════════════════════╗
║     СТАТИСТИКА ЖЕЛЕЗНОДОРОЖНОЙ ЛИНИИ         ║
╠══════════════════════════════════════════════╣
║ Линия: {line_data['name']}
║ Станций на линии: {len(line_data['stations'])}
║ Электропоездов: {stats.get('total_trains', 0)}
╠══════════════════════════════════════════════╣
║ ЗАДЕРЖКИ:
║   • Средняя задержка: {stats.get('avg_delay', 0):.1f} мин
║   • Максимальная задержка: {stats.get('max_delay', 0)} мин
║   • Поездов с задержкой: {stats.get('delayed_trains', 0)}
╠══════════════════════════════════════════════╣
║ ПАССАЖИРОПОТОК:
║   • Всего пассажиров: {stats.get('total_passengers', 0)}
║   • Средняя загрузка: {stats.get('avg_passengers', 0):.0f} пасс/поезд
╠══════════════════════════════════════════════╣
║ ЭКСПЛУАТАЦИЯ:
║   • Всего совершено рейсов: {stats.get('total_trips', 0)}
║   • Обновлений системы: {self.db.data['statistics']['total_updates']}
║   • Система активна с: {self.db.data['statistics']['last_reset']}
╚══════════════════════════════════════════════╝
"""
        text_area.insert(END, stats_text)
        text_area.configure(state=DISABLED)
    
    def reset_simulation(self):
        """Сброс симуляции к начальному состоянию"""
        if messagebox.askyesno("Сброс симуляции", 
                               "Вы уверены, что хотите сбросить симуляцию?\n"
                               "Все электрички вернутся на случайные позиции."):
            self.db.create_default_data()
            self.refresh_display()
            messagebox.showinfo("Сброс", "Симуляция успешно сброшена!")
    
    def on_closing(self):
        """Обработка закрытия окна"""
        if messagebox.askokcancel("Выход", "Завершить работу приложения?"):
            self.update_thread_running = False
            self.root.destroy()




def main():
    """Главная функция запуска приложения"""
    root = Tk()
    
    
    style = ttk.Style()
    style.theme_use('clam')
    
    app = TrainTrackerApp(root)
    root.protocol("WM_DELETE_WINDOW", app.on_closing)
    
    
    root.update_idletasks()
    width = root.winfo_width()
    height = root.winfo_height()
    x = (root.winfo_screenwidth() // 2) - (width // 2)
    y = (root.winfo_screenheight() // 2) - (height // 2)
    root.geometry(f'{1400}x{800}+{x}+{y}')
    
    root.mainloop()


if __name__ == "__main__":
    main()