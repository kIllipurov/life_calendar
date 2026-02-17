import tkinter as tk
from tkinter import ttk

class LeftPanel(tk.Frame):
    def __init__(self, parent):
        super().__init__(parent, bg="#f8f9fa")
        self.configure(bg="#f8f9fa")

        # ----- Инстансы -----
        inst_header = tk.Frame(self, bg="#f8f9fa")
        inst_header.pack(fill=tk.X, padx=10, pady=(15, 5))

        tk.Label(inst_header, text="Мои инстансы", font=("Arial", 11, "bold"),
                 bg="#f8f9fa").pack(side=tk.LEFT)
        tk.Label(inst_header, text="▼", font=("Arial", 10),
                 bg="#f8f9fa", fg="gray").pack(side=tk.LEFT, padx=(5, 0))

        self.btn_add_instance = tk.Button(inst_header, text="+", font=("Arial", 12, "bold"),
                                          width=2, relief=tk.FLAT, bd=1, bg="#f0f0f0")
        self.btn_add_instance.pack(side=tk.LEFT, padx=(10, 2))

        self.btn_remove_instance = tk.Button(inst_header, text="−", font=("Arial", 12, "bold"),
                                             width=2, relief=tk.FLAT, bd=1, bg="#f0f0f0")
        self.btn_remove_instance.pack(side=tk.LEFT)

        # Список инстансов (пока заглушка)
        self.instances_listbox = tk.Listbox(self, height=5, bg="white")
        self.instances_listbox.pack(fill=tk.X, padx=10, pady=5)

        # Разделитель
        ttk.Separator(self, orient=tk.HORIZONTAL).pack(fill=tk.X, padx=10, pady=15)

        # ----- Маски -----
        mask_header = tk.Frame(self, bg="#f8f9fa")
        mask_header.pack(fill=tk.X, padx=10, pady=(0, 5))

        tk.Label(mask_header, text="Мои маски", font=("Arial", 11, "bold"),
                 bg="#f8f9fa").pack(side=tk.LEFT)
        tk.Label(mask_header, text="▼", font=("Arial", 10),
                 bg="#f8f9fa", fg="gray").pack(side=tk.LEFT, padx=(5, 0))

        self.btn_add_mask = tk.Button(mask_header, text="+", font=("Arial", 12, "bold"),
                                      width=2, relief=tk.FLAT, bd=1, bg="#f0f0f0")
        self.btn_add_mask.pack(side=tk.LEFT, padx=(10, 2))

        self.btn_remove_mask = tk.Button(mask_header, text="−", font=("Arial", 12, "bold"),
                                         width=2, relief=tk.FLAT, bd=1, bg="#f0f0f0")
        self.btn_remove_mask.pack(side=tk.LEFT)

        # Список масок с прокруткой
        mask_list_frame = tk.Frame(self, bg="#f8f9fa")
        mask_list_frame.pack(fill=tk.BOTH, expand=True, padx=10, pady=5)
        self.masks_listbox = tk.Listbox(mask_list_frame, height=8, bg="white")
        self.masks_listbox.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        scrollbar = ttk.Scrollbar(mask_list_frame, orient=tk.VERTICAL, command=self.masks_listbox.yview)
        scrollbar.pack(side=tk.RIGHT, fill=tk.Y)
        self.masks_listbox.config(yscrollcommand=scrollbar.set)

        # Для хранения соответствия индексов и id масок
        self.mask_ids = []

        # Растягивающийся заполнитель
        filler = tk.Frame(self, bg="#f8f9fa")
        filler.pack(fill=tk.BOTH, expand=True)

        # Колбэки (устанавливаются контроллером)
        self.on_add_instance = None
        self.on_remove_instance = None
        self.on_add_mask = None
        self.on_remove_mask = None

        # Привязка кнопок
        self.btn_add_instance.config(command=self._add_instance_clicked)
        self.btn_remove_instance.config(command=self._remove_instance_clicked)
        self.btn_add_mask.config(command=self._add_mask_clicked)
        self.btn_remove_mask.config(command=self._remove_mask_clicked)

    def _add_instance_clicked(self):
        if self.on_add_instance:
            self.on_add_instance()

    def _remove_instance_clicked(self):
        if self.on_remove_instance:
            selection = self.instances_listbox.curselection()
            if selection:
                # В будущем будем передавать ID инстанса
                self.on_remove_instance(selection[0])

    def _add_mask_clicked(self):
        if self.on_add_mask:
            self.on_add_mask()

    def _remove_mask_clicked(self):
        if self.on_remove_mask:
            mask_id = self.get_selected_mask_id()
            if mask_id is not None:
                self.on_remove_mask(mask_id)

    def refresh_instances(self, instances):
        """Обновить список инстансов (instances – список строк или объектов с name)."""
        self.instances_listbox.delete(0, tk.END)
        for inst in instances:
            # Предполагаем, что у объекта есть поле name
            self.instances_listbox.insert(tk.END, inst.name)

    def refresh_masks(self, masks):
        """Обновить список масок. masks – список объектов Mask."""
        self.masks_listbox.delete(0, tk.END)
        self.mask_ids.clear()
        for mask in masks:
            self.masks_listbox.insert(tk.END, mask.name)
            self.mask_ids.append(mask.id)

    def get_selected_mask_index(self):
        selection = self.masks_listbox.curselection()
        return selection[0] if selection else -1

    def get_selected_mask_id(self):
        idx = self.get_selected_mask_index()
        if idx != -1 and idx < len(self.mask_ids):
            return self.mask_ids[idx]
        return None