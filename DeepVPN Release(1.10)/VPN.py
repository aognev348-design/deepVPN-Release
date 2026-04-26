import tkinter as tk
from tkinter import ttk, messagebox
import requests
import subprocess
import os
import re
import threading
import json
from urllib.parse import unquote

# Цвета для серого фона
BG_COLOR = "#2b2b2b"
FG_COLOR = "#ffffff"
BTN_BG = "#3c3f41"
BTN_ACTIVE = "#5a5e62"
ACCENT = "#4c8bb5"
WARNING_COLOR = "#f44336"
SUCCESS_COLOR = "#4caf50"
LOADING_COLOR = "#ff9800"

class DeepVPN:
    def __init__(self, root):
        self.root = root
        self.root.title("DeepVPN 1.10")
        self.root.geometry("1600x750")
        self.root.configure(bg=BG_COLOR)
        
        try:
            self.root.iconbitmap(default='icon.ico')
        except:
            pass
        
        self.configs = []
        self.selected_config = None
        self.current_profile = None
        self.ping_results = {}
        
        # Твой путь к Hiddify
        self.hiddify_path = r"C:\Program Files\Hiddify\Hiddify.exe"
        
        # Профили (конфиги НЕ загружены по умолчанию, кроме ручных)
        self.profiles = {
            "📋 Белые списки (Россия)": {
                "urls": [
                    "https://raw.githubusercontent.com/GoldCaviar/vpn-configs-for-russia/refs/heads/main/Vless-Reality-White-Lists-Rus-Mobile.txt"
                ],
                "type": "white",
                "icon": "📋",
                "loaded": False
            },
            "🚫 Чёрные списки (Мир)": {
                "urls": [
                    "https://raw.githubusercontent.com/igareck/vpn-configs-for-russia/refs/heads/main/BLACK_VLESS_RUS.txt"
                ],
                "type": "black",
                "icon": "🚫",
                "loaded": False
            },
            "🟢 Goida VPN (Сборник)": {
                "urls": [
                    "https://raw.githubusercontent.com/AvenCores/goida-vpn-configs/main/githubmirror/19.txt"
                ],
                "type": "goida",
                "icon": "🟢",
                "loaded": False
            },
            "⭐ Мои ручные конфиги": {
                "urls": [],
                "type": "manual",
                "icon": "⭐",
                "is_manual": True,
                "loaded": True  # Ручные конфиги загружены по умолчанию
            }
        }
        
        # Ручные конфиги (предустановленные, загружаются сразу)
        self.manual_configs = [
            "vless://e8d06b09-acd9-448c-9874-3c36151d36ee@104.26.3.125:2052?security=none&type=ws&path=%2F%F0%9F%94%92%20%5BBy%20EbraSha%5D&host=icy-wildflower-2590.lihuifeng595.workers.dev&encryption=none#%5BOpenRay%5D%20%F0%9F%87%A8%F0%9F%87%A6%20CA-11586",
            "vless://ba50b255-ae58-4d50-9411-5652992fbaa0@158.160.248.0:9443?security=reality&sni=ads.x5.ru&fp=chrome&pbk=lgHn0b7RkmRDQWBmALPQf3GtFVeccjLrO5d-JkMnngU&sid=aabb&type=tcp&flow=xtls-rprx-vision&packetEncoding=xudp&encryption=none#🇫🇷 France - Быстрый сервер",
            "vless://7e7452f2-1004-45ed-a55a-f9d474e152c7@est-def.sbrf-cdn342.ru:443?encryption=none&flow=xtls-rprx-vision&packetEncoding=xudp&security=tls&sni=sub.sbrf-cdn342.ru&type=tcp#🇪🇪 Estonia - Стабильный"
        ]
        
        self.manual_configs_file = "deepvpn_manual.json"
        self.load_manual_configs()
        
        style = ttk.Style()
        style.theme_use('clam')
        style.configure("Treeview", background=BG_COLOR, foreground=FG_COLOR, fieldbackground=BG_COLOR)
        style.configure("Treeview.Heading", background=BTN_BG, foreground=FG_COLOR)
        style.map('Treeview', background=[('selected', ACCENT)])
        
        self.create_widgets()
        self.check_hiddify()
        
        # При запуске сразу загружаем ручные конфиги
        self.load_manual_profile()
    
    def load_manual_configs(self):
        """Загружает ручные конфиги из файла"""
        if os.path.exists(self.manual_configs_file):
            try:
                with open(self.manual_configs_file, 'r', encoding='utf-8') as f:
                    saved = json.load(f)
                    if isinstance(saved, list):
                        self.manual_configs = saved
            except:
                pass
        self.save_manual_configs()
    
    def save_manual_configs(self):
        """Сохраняет ручные конфиги в файл"""
        with open(self.manual_configs_file, 'w', encoding='utf-8') as f:
            json.dump(self.manual_configs, f, ensure_ascii=False, indent=2)
    
    def check_hiddify(self):
        if os.path.exists(self.hiddify_path):
            return True
        else:
            self.hiddify_path = None
            return False
    
    def create_widgets(self):
        # Верхняя панель с логотипом
        top_frame = tk.Frame(self.root, bg=BG_COLOR)
        top_frame.pack(pady=10, fill=tk.X)
        
        logo_label = tk.Label(top_frame, text="🌊 DeepVPN", font=("Arial", 18, "bold"), 
                              bg=BG_COLOR, fg=ACCENT)
        logo_label.pack(side=tk.LEFT, padx=20)
        
        # Кнопки действий
        button_frame = tk.Frame(top_frame, bg=BG_COLOR)
        button_frame.pack(side=tk.RIGHT, padx=10)
        
        self.ping_btn = tk.Button(button_frame, text="📡 Тест пинга", command=self.test_all_pings,
                                  bg=BTN_BG, fg=FG_COLOR, padx=12, pady=5, relief=tk.FLAT,
                                  activebackground=BTN_ACTIVE, activeforeground=FG_COLOR)
        self.ping_btn.pack(side=tk.LEFT, padx=3)
        
        self.add_manual_btn = tk.Button(button_frame, text="➕ Добавить в ручные", command=self.add_manual_link,
                                        bg=BTN_BG, fg=FG_COLOR, padx=12, pady=5, relief=tk.FLAT,
                                        activebackground=BTN_ACTIVE, activeforeground=FG_COLOR)
        self.add_manual_btn.pack(side=tk.LEFT, padx=3)
        
        self.connect_btn = tk.Button(button_frame, text="🔌 Подключиться", command=self.connect_vpn,
                                     bg=ACCENT, fg=FG_COLOR, padx=15, pady=5, relief=tk.FLAT,
                                     activebackground=BTN_ACTIVE, activeforeground=FG_COLOR, 
                                     state=tk.DISABLED, font=("Arial", 10, "bold"))
        self.connect_btn.pack(side=tk.LEFT, padx=3)
        
        # Статус
        status_frame = tk.Frame(self.root, bg=BG_COLOR)
        status_frame.pack(fill=tk.X, padx=20, pady=(0, 10))
        
        self.status_label = tk.Label(status_frame, text="● Проверка Hiddify...", 
                                      bg=BG_COLOR, fg=LOADING_COLOR,
                                      font=("Arial", 9))
        self.status_label.pack(side=tk.LEFT)
        
        self.server_count_label = tk.Label(status_frame, text="Серверов: 0", 
                                           bg=BG_COLOR, fg="#aaaaaa", font=("Arial", 9))
        self.server_count_label.pack(side=tk.RIGHT)
        
        # Панель с профилями
        profile_frame = tk.Frame(self.root, bg=BG_COLOR)
        profile_frame.pack(fill=tk.X, padx=20, pady=5)
        
        tk.Label(profile_frame, text="📁 Профили:", bg=BG_COLOR, fg=FG_COLOR, font=("Arial", 10, "bold")).pack(side=tk.LEFT, padx=5)
        
        self.profile_var = tk.StringVar()
        self.profile_combo = ttk.Combobox(profile_frame, textvariable=self.profile_var, 
                                          values=list(self.profiles.keys()),
                                          state="readonly", width=30)
        self.profile_combo.pack(side=tk.LEFT, padx=5)
        self.profile_combo.bind("<<ComboboxSelected>>", self.on_profile_selected)
        
        self.load_profile_btn = tk.Button(profile_frame, text="🔄 Загрузить профиль", command=self.load_selected_profile,
                                          bg=BTN_BG, fg=FG_COLOR, padx=10, pady=3, relief=tk.FLAT,
                                          activebackground=BTN_ACTIVE, activeforeground=FG_COLOR)
        self.load_profile_btn.pack(side=tk.LEFT, padx=5)
        
        # Индикатор загрузки профиля
        self.profile_status_label = tk.Label(profile_frame, text="", bg=BG_COLOR, fg=SUCCESS_COLOR, font=("Arial", 9))
        self.profile_status_label.pack(side=tk.LEFT, padx=10)
        
        # Таблица с серверами
        columns = ("type", "country", "server", "ping", "remark")
        self.tree = ttk.Treeview(self.root, columns=columns, show="headings", height=18)
        
        self.tree.heading("type", text="📌 Тип")
        self.tree.heading("country", text="🌍 Страна")
        self.tree.heading("server", text="🖥️ Сервер")
        self.tree.heading("ping", text="📡 Пинг (мс)")
        self.tree.heading("remark", text="📝 Информация")
        
        self.tree.column("type", width=90)
        self.tree.column("country", width=140)
        self.tree.column("server", width=160)
        self.tree.column("ping", width=80)
        self.tree.column("remark", width=480)
        
        scrollbar = ttk.Scrollbar(self.root, orient=tk.VERTICAL, command=self.tree.yview)
        self.tree.configure(yscrollcommand=scrollbar.set)
        
        self.tree.pack(side=tk.LEFT, fill=tk.BOTH, expand=True, padx=(20, 0), pady=10)
        scrollbar.pack(side=tk.RIGHT, fill=tk.Y, pady=10, padx=(0, 20))
        
        self.tree.bind("<<TreeviewSelect>>", self.on_select)
        self.tree.bind("<Button-3>", self.show_context_menu)
        
        # Нижняя панель
        bottom_frame = tk.Frame(self.root, bg=BG_COLOR)
        bottom_frame.pack(fill=tk.X, pady=10)
        
        self.info_label = tk.Label(bottom_frame, text="💡 Ручные конфиги уже загружены! Выберите другой профиль для загрузки", 
                                   bg=BG_COLOR, fg="#aaaaaa", font=("Arial", 9))
        self.info_label.pack()
        
        about_btn = tk.Button(bottom_frame, text="О программе", command=self.show_about,
                              bg=BTN_BG, fg=FG_COLOR, padx=10, pady=3, relief=tk.FLAT,
                              activebackground=BTN_ACTIVE, activeforeground=FG_COLOR,
                              font=("Arial", 8))
        about_btn.pack(pady=5)
    
    def on_profile_selected(self, event):
        """Когда выбран профиль, показываем его статус"""
        profile_name = self.profile_var.get()
        if profile_name:
            profile = self.profiles[profile_name]
            if profile.get('loaded', False):
                self.profile_status_label.config(text="✅ Уже загружен", fg=SUCCESS_COLOR)
            else:
                self.profile_status_label.config(text="⏳ Не загружен. Нажмите 'Загрузить профиль'", fg=LOADING_COLOR)
    
    def load_selected_profile(self):
        """Загружает выбранный профиль"""
        profile_name = self.profile_var.get()
        if not profile_name:
            messagebox.showwarning("Предупреждение", "Выберите профиль!")
            return
        
        profile = self.profiles[profile_name]
        
        # Если профиль уже загружен, просто показываем его
        if profile.get('loaded', False) and profile_name != "⭐ Мои ручные конфиги":
            self.configs = profile.get('configs', [])
            self.current_profile = profile_name
            self.update_table()
            hiddify_ok = self.check_hiddify()
            self.status_label.config(text=f"● {'✅ Hiddify готов' if hiddify_ok else '❌ Hiddify не найден'} | Профиль: {profile['icon']} {profile_name}", 
                                      fg=SUCCESS_COLOR if hiddify_ok else WARNING_COLOR)
            self.server_count_label.config(text=f"Серверов: {len(self.configs)}")
            messagebox.showinfo("DeepVPN", f"Профиль '{profile_name}' уже загружен!\n\nСерверов: {len(self.configs)}")
            return
        
        self.current_profile = profile_name
        self.load_profile_btn.config(state=tk.DISABLED)
        self.profile_status_label.config(text="⏳ Загрузка...", fg=LOADING_COLOR)
        
        thread = threading.Thread(target=self._load_profile_thread, args=(profile_name, profile))
        thread.daemon = True
        thread.start()
    
    def load_manual_profile(self):
        """Загружает ручные конфиги при запуске"""
        profile_name = "⭐ Мои ручные конфиги"
        profile = self.profiles[profile_name]
        
        all_configs = []
        for link in self.manual_configs:
            config = self.parse_vless(link, "manual", profile_name)
            if config:
                all_configs.append(config)
        
        self.configs = all_configs
        self.current_profile = profile_name
        profile['configs'] = all_configs
        profile['loaded'] = True
        self.update_table()
        
        hiddify_ok = self.check_hiddify()
        self.status_label.config(text=f"● {'✅ Hiddify готов' if hiddify_ok else '❌ Hiddify не найден'} | Профиль: ⭐ Мои ручные конфиги (загружен)", 
                                  fg=SUCCESS_COLOR if hiddify_ok else WARNING_COLOR)
        self.server_count_label.config(text=f"Серверов: {len(self.configs)}")
        
        # Устанавливаем профиль в комбобокс
        self.profile_var.set(profile_name)
        self.profile_status_label.config(text="✅ Загружен", fg=SUCCESS_COLOR)
    
    def _load_profile_thread(self, profile_name, profile):
        """Поток для загрузки профиля"""
        all_configs = []
        errors = []
        
        if profile.get('is_manual', False) or profile['type'] == 'manual':
            for link in self.manual_configs:
                config = self.parse_vless(link, "manual", profile_name)
                if config:
                    all_configs.append(config)
        else:
            for url in profile['urls']:
                try:
                    response = requests.get(url, timeout=15)
                    response.raise_for_status()
                    
                    content = response.text
                    lines = content.split('\n')
                    
                    for line in lines:
                        line = line.strip()
                        if line.startswith('vless://'):
                            config = self.parse_vless(line, profile['type'], profile_name)
                            if config:
                                all_configs.append(config)
                    
                except Exception as e:
                    errors.append(f"{profile_name}: {str(e)}")
        
        self.root.after(0, self._update_gui_after_load, all_configs, errors, profile_name, profile)
    
    def _update_gui_after_load(self, all_configs, errors, profile_name, profile):
        """Обновляет интерфейс после загрузки профиля"""
        self.configs = all_configs
        profile['configs'] = all_configs
        profile['loaded'] = True
        self.ping_results = {}
        self.update_table()
        
        hiddify_ok = self.check_hiddify()
        self.status_label.config(text=f"● {'✅ Hiddify готов' if hiddify_ok else '❌ Hiddify не найден'} | Профиль: {profile['icon']} {profile_name}", 
                                  fg=SUCCESS_COLOR if hiddify_ok else WARNING_COLOR)
        
        self.server_count_label.config(text=f"Серверов: {len(self.configs)}")
        self.load_profile_btn.config(state=tk.NORMAL)
        self.profile_status_label.config(text="✅ Загружен", fg=SUCCESS_COLOR)
        
        if errors:
            error_msg = "Ошибки загрузки:\n" + "\n".join(errors[:3])
            messagebox.showwarning("Предупреждение", error_msg)
        else:
            messagebox.showinfo("DeepVPN", f"Профиль '{profile_name}' загружен!\n\n"
                                          f"📡 Серверов в профиле: {len(self.configs)}\n\n"
                                          f"Выбери сервер и подключайся.")
        
        if not hiddify_ok:
            messagebox.showwarning("Hiddify не найден", 
                "DeepVPN не может найти Hiddify!\n\n"
                "Убедись что Hiddify установлен по пути:\n"
                "C:\\Program Files\\Hiddify\\Hiddify.exe")
    
    def update_table(self):
        """Обновляет таблицу с текущими конфигами"""
        self.tree.delete(*self.tree.get_children())
        
        for config in self.configs:
            if config['type'] == 'white':
                type_display = "📋 Белый"
            elif config['type'] == 'black':
                type_display = "🚫 Чёрный"
            elif config['type'] == 'goida':
                type_display = "🟢 Goida"
            else:
                type_display = "⭐ Ручной"
            
            ping_display = self.ping_results.get(id(config), "—")
            
            self.tree.insert("", tk.END, values=(
                type_display,
                config.get('country', 'Unknown'),
                config.get('server', 'N/A'),
                ping_display,
                config.get('remark', '')[:80]
            ))
    
    def show_context_menu(self, event):
        """Показывает контекстное меню для удаления ручных конфигов"""
        item = self.tree.identify_row(event.y)
        if item:
            self.tree.selection_set(item)
            values = self.tree.item(item, "values")
            if values and values[0] == "⭐ Ручной":
                menu = tk.Menu(self.root, tearoff=0, bg=BTN_BG, fg=FG_COLOR)
                menu.add_command(label="🗑️ Удалить этот конфиг", command=self.delete_selected_manual)
                menu.post(event.x_root, event.y_root)
    
    def delete_selected_manual(self):
        """Удаляет выбранный ручной конфиг"""
        selection = self.tree.selection()
        if not selection:
            return
        
        index = self.tree.index(selection[0])
        
        if 0 <= index < len(self.configs):
            config_to_delete = self.configs[index]
            if config_to_delete['type'] == 'manual':
                if config_to_delete['full_link'] in self.manual_configs:
                    self.manual_configs.remove(config_to_delete['full_link'])
                    self.save_manual_configs()
                    # Перезагружаем ручной профиль
                    if self.current_profile == "⭐ Мои ручные конфиги":
                        self.load_manual_profile()
                    else:
                        # Просто обновляем список ручных для будущих загрузок
                        pass
                    messagebox.showinfo("Успех", "Ручной конфиг удалён!")
    
    def add_manual_link(self):
        """Открывает окно для добавления ручной ссылки"""
        dialog = tk.Toplevel(self.root)
        dialog.title("Добавить в ручные конфиги")
        dialog.geometry("700x250")
        dialog.configure(bg=BG_COLOR)
        dialog.transient(self.root)
        dialog.grab_set()
        
        tk.Label(dialog, text="Вставьте VLESS ссылку:", bg=BG_COLOR, fg=FG_COLOR, font=("Arial", 10)).pack(pady=10)
        
        text_entry = tk.Text(dialog, height=5, width=80, bg=BTN_BG, fg=FG_COLOR, insertbackground=FG_COLOR)
        text_entry.pack(padx=20, pady=10)
        
        tk.Label(dialog, text="Подсказка: ссылка должна начинаться с vless://", bg=BG_COLOR, fg="#aaaaaa", font=("Arial", 8)).pack()
        
        def save_link():
            link = text_entry.get("1.0", tk.END).strip()
            if link and link.startswith('vless://'):
                if link not in self.manual_configs:
                    self.manual_configs.append(link)
                    self.save_manual_configs()
                    if self.current_profile == "⭐ Мои ручные конфиги":
                        self.load_manual_profile()
                    dialog.destroy()
                    messagebox.showinfo("Успех", "Ссылка добавлена в ручные конфиги!")
                else:
                    messagebox.showwarning("Внимание", "Эта ссылка уже есть в ручных конфигах!")
            else:
                messagebox.showerror("Ошибка", "Неверная VLESS ссылка!\nОна должна начинаться с vless://")
        
        tk.Button(dialog, text="Добавить", command=save_link, bg=ACCENT, fg=FG_COLOR, padx=20, pady=5).pack(pady=10)
    
    def test_all_pings(self):
        """Тестирует пинг всех серверов в отдельном потоке"""
        if not self.configs:
            messagebox.showwarning("Предупреждение", "Сначала загрузите профиль!")
            return
        
        self.status_label.config(text="⏳ Тестирование пинга...", fg=LOADING_COLOR)
        self.ping_btn.config(state=tk.DISABLED)
        self.root.update()
        
        thread = threading.Thread(target=self._test_pings_thread)
        thread.daemon = True
        thread.start()
    
    def _test_pings_thread(self):
        """Поток для тестирования пинга"""
        results = {}
        total = len(self.configs)
        
        for i, config in enumerate(self.configs):
            server = config.get('server', '')
            ping_time = self.ping_host(server)
            results[id(config)] = ping_time
            
            if (i + 1) % 20 == 0:
                self.root.after(0, lambda: self.status_label.config(text=f"⏳ Тестирование... {i+1}/{total}", fg=LOADING_COLOR))
        
        self.ping_results = results
        self.root.after(0, self._update_ping_display)
    
    def ping_host(self, host):
        """Пингует хост и возвращает время в мс"""
        try:
            param = '-n' if os.name == 'nt' else '-c'
            command = ['ping', param, '1', host]
            result = subprocess.run(command, capture_output=True, text=True, timeout=5)
            
            if result.returncode == 0:
                if os.name == 'nt':
                    match = re.search(r'время[=<>](\d+)мс', result.stdout)
                else:
                    match = re.search(r'time[=<>](\d+\.?\d*)', result.stdout)
                
                if match:
                    return int(float(match.group(1)))
            return "❌"
        except:
            return "❌"
    
    def _update_ping_display(self):
        """Обновляет отображение пинга в таблице"""
        self.update_table()
        
        hiddify_ok = self.check_hiddify()
        profile = self.profiles.get(self.current_profile, {})
        profile_icon = profile.get('icon', '📁')
        
        self.status_label.config(text=f"● {'✅ Hiddify готов' if hiddify_ok else '❌ Hiddify не найден'} | Профиль: {profile_icon} {self.current_profile}", 
                                  fg=SUCCESS_COLOR if hiddify_ok else WARNING_COLOR)
        self.ping_btn.config(state=tk.NORMAL)
    
    def parse_vless(self, vless_url, config_type, source_name):
        """Парсит VLESS ссылку"""
        config = {}
        try:
            parts = vless_url[8:].split('#')
            
            main_part = parts[0]
            if len(parts) > 1:
                remark = unquote(parts[1])
                config['remark'] = remark
            else:
                config['remark'] = ''
            
            at_split = main_part.split('@')
            if len(at_split) < 2:
                return None
            
            uuid = at_split[0]
            server_part = at_split[1]
            
            if '?' in server_part:
                server_port, params = server_part.split('?', 1)
            else:
                server_port = server_part
                params = ''
            
            if ':' in server_port:
                server, port = server_port.split(':')
                config['server'] = server
                config['port'] = port
            else:
                config['server'] = server_port
                config['port'] = '443'
            
            param_dict = {}
            if params:
                for param in params.split('&'):
                    if '=' in param:
                        key, value = param.split('=', 1)
                        param_dict[key] = value
            
            config['uuid'] = uuid
            config['params'] = param_dict
            config['full_link'] = vless_url
            config['type'] = config_type
            config['source'] = source_name
            
            # Определяем страну
            remark_text = config['remark']
            flag_match = re.search(r'[\U0001F1E6-\U0001F1FF]{2}', remark_text)
            if flag_match:
                flag = flag_match.group()
                country_map = {
                    '🇷🇺': 'Россия', '🇩🇪': 'Германия', '🇫🇷': 'Франция', '🇳🇱': 'Нидерланды',
                    '🇫🇮': 'Финляндия', '🇪🇪': 'Эстония', '🇧🇾': 'Беларусь', '🇵🇱': 'Польша',
                    '🇸🇪': 'Швеция', '🇦🇹': 'Австрия', '🇧🇬': 'Болгария', '🇭🇰': 'Гонконг',
                    '🇮🇳': 'Индия', '🇮🇹': 'Италия', '🇱🇻': 'Латвия', '🇱🇹': 'Литва',
                    '🇸🇬': 'Сингапур', '🇨🇭': 'Швейцария', '🇬🇧': 'Великобритания', '🇺🇸': 'США',
                    '🇨🇦': 'Канада', '🇹🇷': 'Турция', '🇪🇺': 'Европа'
                }
                if flag in country_map:
                    config['country'] = f"{flag} {country_map[flag]}"
                else:
                    config['country'] = flag + ' ' + remark_text[2:25]
            elif 'Russia' in remark_text or 'Россия' in remark_text:
                config['country'] = '🇷🇺 Россия'
            elif 'Germany' in remark_text or 'Германия' in remark_text:
                config['country'] = '🇩🇪 Германия'
            elif 'France' in remark_text or 'Франция' in remark_text:
                config['country'] = '🇫🇷 Франция'
            elif 'Canada' in remark_text or 'Канада' in remark_text or 'CA-' in remark_text:
                config['country'] = '🇨🇦 Канада'
            elif 'Estonia' in remark_text or 'Эстония' in remark_text:
                config['country'] = '🇪🇪 Эстония'
            elif 'Netherlands' in remark_text or 'Нидерланды' in remark_text:
                config['country'] = '🇳🇱 Нидерланды'
            elif 'Finland' in remark_text or 'Финляндия' in remark_text:
                config['country'] = '🇫🇮 Финляндия'
            elif 'Belarus' in remark_text or 'Беларусь' in remark_text:
                config['country'] = '🇧🇾 Беларусь'
            elif 'Poland' in remark_text or 'Польша' in remark_text:
                config['country'] = '🇵🇱 Польша'
            elif 'Sweden' in remark_text or 'Швеция' in remark_text:
                config['country'] = '🇸🇪 Швеция'
            elif 'United States' in remark_text or 'США' in remark_text:
                config['country'] = '🇺🇸 США'
            elif 'Turkey' in remark_text or 'Турция' in remark_text:
                config['country'] = '🇹🇷 Турция'
            else:
                config['country'] = remark_text[:30] if remark_text else config['server']
            
            return config
            
        except Exception as e:
            print(f"Ошибка парсинга: {e}")
            return None
    
    def on_select(self, event):
        selection = self.tree.selection()
        if selection:
            index = self.tree.index(selection[0])
            if 0 <= index < len(self.configs):
                self.selected_config = self.configs[index]
                self.connect_btn.config(state=tk.NORMAL)
                
                type_text = self.selected_config['type']
                if type_text == 'white':
                    type_icon = "📋"
                elif type_text == 'black':
                    type_icon = "🚫"
                elif type_text == 'goida':
                    type_icon = "🟢"
                else:
                    type_icon = "⭐"
                
                self.info_label.config(text=f"✅ Выбран [{type_icon}]: {self.selected_config.get('country')} | {self.selected_config.get('server')}")
            else:
                self.selected_config = None
                self.connect_btn.config(state=tk.DISABLED)
        else:
            self.selected_config = None
            self.connect_btn.config(state=tk.DISABLED)
    
    def connect_vpn(self):
        if not self.selected_config:
            messagebox.showwarning("Предупреждение", "Сначала выберите сервер!")
            return
        
        if not self.check_hiddify():
            messagebox.showerror("Ошибка", 
                "Hiddify не найден по пути:\n"
                "C:\\Program Files\\Hiddify\\Hiddify.exe\n\n"
                "Установи Hiddify и перезапусти DeepVPN")
            return
        
        self.status_label.config(text="⏳ Запуск Hiddify...", fg=LOADING_COLOR)
        self.connect_btn.config(state=tk.DISABLED)
        self.root.update()
        
        try:
            subprocess.Popen([self.hiddify_path], shell=True)
            
            self.root.clipboard_clear()
            self.root.clipboard_append(self.selected_config['full_link'])
            
            hiddify_ok = self.check_hiddify()
            profile = self.profiles.get(self.current_profile, {})
            profile_icon = profile.get('icon', '📁')
            
            self.status_label.config(text=f"● {'✅ Hiddify готов' if hiddify_ok else '❌ Hiddify не найден'} | Профиль: {profile_icon} {self.current_profile}", 
                                      fg=SUCCESS_COLOR if hiddify_ok else WARNING_COLOR)
            
            type_text = self.selected_config['type']
            if type_text == 'white':
                type_name = "Белый список"
                type_icon = "📋"
            elif type_text == 'black':
                type_name = "Чёрный список"
                type_icon = "🚫"
            elif type_text == 'goida':
                type_name = "Goida VPN"
                type_icon = "🟢"
            else:
                type_name = "Ручное добавление"
                type_icon = "⭐"
            
            messagebox.showinfo("DeepVPN - Готово!", 
                f"✅ Hiddify успешно запущен!\n\n"
                f"📌 Тип: {type_icon} {type_name}\n"
                f"🌍 Сервер: {self.selected_config.get('country')}\n"
                f"🖥️ Адрес: {self.selected_config.get('server')}\n\n"
                f"📋 В открывшемся окне Hiddify:\n"
                f"   1. Нажми на кнопку '+' (Новый профиль)\n"
                f"   2. Выбери 'Импорт из буфера обмена'\n"
                f"   3. Нажми на переключатель для подключения\n\n"
                f"💡 Ссылка уже скопирована в буфер обмена!")
            
        except Exception as e:
            self.status_label.config(text="❌ Ошибка запуска", fg=WARNING_COLOR)
            messagebox.showerror("Ошибка", f"Не удалось запустить Hiddify:\n{str(e)}")
        finally:
            self.connect_btn.config(state=tk.NORMAL)
    
    def show_about(self):
        messagebox.showinfo("О DeepVPN", 
            "🌊 DeepVPN v1.10\n\n"
            "Быстрый VPN клиент на основе VLESS/Reality\n\n"
            "📁 Профили:\n"
            "   • ⭐ Мои ручные конфиги - загружены сразу\n"
            "   • 📋 Белые списки (Россия) - загружаются по кнопке\n"
            "   • 🚫 Чёрные списки (Мир) - загружаются по кнопке\n"
            "   • 🟢 Goida VPN (Сборник) - загружаются по кнопке\n\n"
            "Функции:\n"
            "   • 📡 Тест пинга всех серверов\n"
            "   • ➕ Добавление своих конфигов\n"
            "   • 🗑️ Удаление ручных конфигов (ПКМ)\n\n"
            "Основано на технологии Hiddify-Next\n"
            "© DeepVPN 2026")

def main():
    root = tk.Tk()
    app = DeepVPN(root)
    root.mainloop()

if __name__ == "__main__":
    main()