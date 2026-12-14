"""Ekran 1: Ana Menü ve Kontrol Paneli (tk.Tk)."""

from __future__ import annotations

from pathlib import Path
import tkinter as tk
from tkinter import filedialog, messagebox, ttk
from typing import Optional

from models import StudentRepository
from storage import (
    DEFAULT_DATA_PATH,
    export_students_csv,
    get_sample_students,
    import_students_csv,
    load_students_json,
    save_students_json,
)
import theme
from ui_detail import StudentDetailWindow
from ui_form import StudentFormWindow
from ui_list import StudentListWindow


class MainApplication(tk.Tk):
    """Öğrenci Kayıt ve Not Takip Sistemi ana penceresi."""

    def __init__(self, data_path: Optional[Path] = None) -> None:
        super().__init__()
        self.title("Öğrenci Kayıt ve Not Takip Sistemi - 2415G2002")
        self.geometry("1120x720")
        self.minsize(980, 640)
        self.configure(bg=theme.BG_APP)

        theme.apply_theme(self)

        self.current_file: Path = Path(data_path) if data_path else DEFAULT_DATA_PATH
        self.repo = StudentRepository()

        self._form_window: Optional[StudentFormWindow] = None
        self._list_window: Optional[StudentListWindow] = None
        self._detail_windows: dict[str, StudentDetailWindow] = {}

        self.var_total = tk.StringVar(value="0")
        self.var_avg = tk.StringVar(value="0.00")
        self.var_passed = tk.StringVar(value="0")
        self.var_failed = tk.StringVar(value="0")
        self.var_pass_rate = tk.StringVar(value="Başarı Oranı: %0.0")
        self.var_file_status = tk.StringVar(value="")

        self._build_menu()
        self._build_ui()
        self._bind_shortcuts()

        self.repo.subscribe(self.refresh_dashboard)
        self._load_startup_data()
        self.protocol("WM_DELETE_WINDOW", self.exit_application)

    def _build_menu(self) -> None:
        menubar = tk.Menu(self)

        file_menu = tk.Menu(menubar, tearoff=0)
        file_menu.add_command(label="Aç (JSON)...", accelerator="Ctrl+O", command=self.open_json_file)
        file_menu.add_command(label="Kaydet", accelerator="Ctrl+S", command=self.save_current_file)
        file_menu.add_command(label="Farklı Kaydet (JSON)...", command=self.save_as_json_file)
        file_menu.add_separator()
        file_menu.add_command(label="CSV İçe Aktar...", command=self.import_csv_file)
        file_menu.add_command(label="CSV Olarak Dışa Aktar...", command=self.export_csv_file)
        file_menu.add_separator()
        file_menu.add_command(label="Çıkış", accelerator="Ctrl+Q", command=self.exit_application)
        menubar.add_cascade(label="Dosya", menu=file_menu)

        screens_menu = tk.Menu(menubar, tearoff=0)
        screens_menu.add_command(label="Yeni Öğrenci Kaydı (Form)", command=lambda: self.open_student_form(None))
        screens_menu.add_command(label="Not ve Öğrenci Listesi (Tablo)", command=self.open_student_list)
        screens_menu.add_command(label="Seçili Öğrenci Karnesi", command=self._open_selected_quick_detail)
        menubar.add_cascade(label="Ekranlar", menu=screens_menu)

        help_menu = tk.Menu(menubar, tearoff=0)
        help_menu.add_command(label="Kullanım Kılavuzu", command=self.show_guide)
        help_menu.add_command(label="Hakkında", command=self.show_about)
        menubar.add_cascade(label="Yardım", menu=help_menu)

        self.config(menu=menubar)

    def _build_ui(self) -> None:
        # Üst Başlık Bandı
        header = tk.Frame(self, bg=theme.BG_HEADER, padx=22, pady=16)
        header.pack(fill="x")

        tk.Label(
            header,
            text="Öğrenci Kayıt ve Not Takip Sistemi",
            font=("Segoe UI", 18, "bold"),
            bg=theme.BG_HEADER,
            fg="#FFFFFF",
        ).pack(anchor="w")
        tk.Label(
            header,
            text="2415G2002 Görsel Programlama Dönem Projesi • Ana Kontrol Paneli",
            font=theme.FONT_SUBTITLE,
            bg=theme.BG_HEADER,
            fg="#CBD5E1",
        ).pack(anchor="w", pady=(3, 0))

        # Alt Durum Çubuğu (main_frame'den önce bottom'a sabitlenir)
        status_bar = tk.Frame(self, bg="#E2E8F0", padx=14, pady=6)
        status_bar.pack(fill="x", side="bottom")
        tk.Label(
            status_bar,
            textvariable=self.var_file_status,
            font=("Segoe UI", 9),
            bg="#E2E8F0",
            fg=theme.TEXT_PRIMARY,
        ).pack(anchor="w")

        main_frame = ttk.Frame(self, style="App.TFrame", padding=18)
        main_frame.pack(fill="both", expand=True)

        # Özet İstatistik Kartları
        stats_frame = tk.Frame(main_frame, bg=theme.BG_APP)
        stats_frame.pack(fill="x", pady=(0, 14))
        for col in range(4):
            stats_frame.columnconfigure(col, weight=1)

        self._create_stat_card(stats_frame, 0, "Toplam Öğrenci", self.var_total, theme.BG_HEADER)
        self._create_stat_card(stats_frame, 1, "Genel Ortalama", self.var_avg, theme.ACCENT)
        self._create_stat_card(stats_frame, 2, "Geçen Öğrenci", self.var_passed, theme.SUCCESS)
        self._create_stat_card(stats_frame, 3, "Kalan Öğrenci", self.var_failed, theme.DANGER)

        # Hızlı Erişim Butonları
        actions_card = tk.Frame(
            main_frame,
            bg=theme.BG_CARD,
            highlightbackground=theme.BORDER,
            highlightthickness=1,
            padx=16,
            pady=12,
        )
        actions_card.pack(fill="x", pady=(0, 14))

        tk.Label(
            actions_card,
            text="Hızlı Ekran Geçişi ve Dosya İşlemleri",
            font=theme.FONT_SECTION,
            bg=theme.BG_CARD,
            fg=theme.BG_HEADER,
        ).pack(anchor="w", pady=(0, 8))

        btn_row = tk.Frame(actions_card, bg=theme.BG_CARD)
        btn_row.pack(fill="x")

        ttk.Button(
            btn_row,
            text="+ Öğrenci Kayıt Ekranı",
            style="Primary.TButton",
            command=lambda: self.open_student_form(None),
        ).pack(side="left", padx=(0, 10))

        ttk.Button(
            btn_row,
            text="Not ve Öğrenci Listesi",
            style="Primary.TButton",
            command=self.open_student_list,
        ).pack(side="left", padx=(0, 10))

        ttk.Button(
            btn_row,
            text="Verileri Kaydet (JSON)",
            style="Secondary.TButton",
            command=self.save_current_file,
        ).pack(side="left", padx=(0, 10))

        ttk.Button(
            btn_row,
            text="CSV Dışa Aktar",
            style="Secondary.TButton",
            command=self.export_csv_file,
        ).pack(side="left", padx=(0, 10))

        tk.Label(
            btn_row,
            textvariable=self.var_pass_rate,
            font=theme.FONT_BODY_BOLD,
            bg=theme.BG_CARD,
            fg=theme.SUCCESS,
        ).pack(side="right")

        # İki Sütunlu Alt Alan: Kayıt Özeti Listbox + Son İşlem Günlüğü
        lists_container = tk.Frame(main_frame, bg=theme.BG_APP)
        lists_container.pack(fill="both", expand=True)
        lists_container.columnconfigure(0, weight=3)
        lists_container.columnconfigure(1, weight=2)
        lists_container.rowconfigure(0, weight=1)

        # Sol Panel: Kayıtlı Öğrenciler Listbox
        left_card = tk.Frame(
            lists_container,
            bg=theme.BG_CARD,
            highlightbackground=theme.BORDER,
            highlightthickness=1,
            padx=14,
            pady=12,
        )
        left_card.grid(row=0, column=0, sticky="nsew", padx=(0, 10))
        left_card.rowconfigure(1, weight=1)
        left_card.columnconfigure(0, weight=1)

        tk.Label(
            left_card,
            text="Kayıtlı Öğrenciler (Çift tıklayarak karne açabilirsiniz)",
            font=theme.FONT_SECTION,
            bg=theme.BG_CARD,
            fg=theme.BG_HEADER,
        ).grid(row=0, column=0, columnspan=2, sticky="w", pady=(0, 8))

        self.listbox_students = tk.Listbox(
            left_card,
            font=theme.FONT_BODY,
            exportselection=False,
            relief="solid",
            bd=1,
            selectbackground=theme.ACCENT,
            selectforeground="#FFFFFF",
        )
        self.listbox_students.grid(row=1, column=0, sticky="nsew")
        s_scroll = ttk.Scrollbar(left_card, orient="vertical", command=self.listbox_students.yview)
        s_scroll.grid(row=1, column=1, sticky="ns")
        self.listbox_students.configure(yscrollcommand=s_scroll.set)
        self.listbox_students.bind("<Double-1>", lambda _e: self._open_selected_quick_detail())

        quick_btn_row = tk.Frame(left_card, bg=theme.BG_CARD)
        quick_btn_row.grid(row=2, column=0, columnspan=2, sticky="ew", pady=(10, 0))

        ttk.Button(
            quick_btn_row,
            text="Seçili Karneyi Aç",
            style="Secondary.TButton",
            command=self._open_selected_quick_detail,
        ).pack(side="left", padx=(0, 8))

        ttk.Button(
            quick_btn_row,
            text="Seçiliyi Düzenle",
            style="Secondary.TButton",
            command=self._edit_selected_quick,
        ).pack(side="left")

        # Sağ Panel: Son İşlem Geçmişi
        right_card = tk.Frame(
            lists_container,
            bg=theme.BG_CARD,
            highlightbackground=theme.BORDER,
            highlightthickness=1,
            padx=14,
            pady=12,
        )
        right_card.grid(row=0, column=1, sticky="nsew")
        right_card.rowconfigure(1, weight=1)
        right_card.columnconfigure(0, weight=1)

        tk.Label(
            right_card,
            text="Son İşlem Geçmişi",
            font=theme.FONT_SECTION,
            bg=theme.BG_CARD,
            fg=theme.BG_HEADER,
        ).grid(row=0, column=0, columnspan=2, sticky="w", pady=(0, 8))

        self.listbox_log = tk.Listbox(
            right_card,
            font=("Consolas", 9),
            relief="solid",
            bd=1,
            bg="#F8FAFC",
            fg=theme.TEXT_PRIMARY,
        )
        self.listbox_log.grid(row=1, column=0, sticky="nsew")
        l_scroll = ttk.Scrollbar(right_card, orient="vertical", command=self.listbox_log.yview)
        l_scroll.grid(row=1, column=1, sticky="ns")
        lx_scroll = ttk.Scrollbar(right_card, orient="horizontal", command=self.listbox_log.xview)
        lx_scroll.grid(row=2, column=0, sticky="ew")
        self.listbox_log.configure(yscrollcommand=l_scroll.set, xscrollcommand=lx_scroll.set)

    def _create_stat_card(
        self,
        parent: tk.Misc,
        column: int,
        title: str,
        value_var: tk.StringVar,
        accent_color: str,
    ) -> None:
        padx = (0, 10) if column < 3 else (0, 0)
        card = tk.Frame(
            parent,
            bg=theme.BG_CARD,
            highlightbackground=theme.BORDER,
            highlightthickness=1,
            padx=14,
            pady=12,
        )
        card.grid(row=0, column=column, sticky="ew", padx=padx)

        tk.Frame(card, bg=accent_color, height=4).pack(fill="x", pady=(0, 8))
        tk.Label(card, text=title, font=theme.FONT_SUBTITLE, bg=theme.BG_CARD, fg=theme.TEXT_MUTED).pack(anchor="w")
        tk.Label(card, textvariable=value_var, font=theme.FONT_STAT, bg=theme.BG_CARD, fg=accent_color).pack(anchor="w")

    def _bind_shortcuts(self) -> None:
        self.bind("<Control-o>", lambda _e: self.open_json_file())
        self.bind("<Control-s>", lambda _e: self.save_current_file())
        self.bind("<Control-q>", lambda _e: self.exit_application())

    def _load_startup_data(self) -> None:
        if self.current_file.exists():
            try:
                students = load_students_json(self.current_file)
                self.repo.replace_all(students, source_label=self.current_file.name)
                return
            except ValueError as exc:
                messagebox.showwarning(
                    "Başlangıç Dosyası Uyarısı",
                    f"Kayıt dosyası okunamadı ({exc}). Örnek verilerle başlatılıyor.",
                    parent=self,
                )

        sample = get_sample_students()
        self.repo.replace_all(sample, source_label="örnek veri seti")
        try:
            save_students_json(self.current_file, sample)
        except ValueError:
            pass
        self.refresh_dashboard()

    def refresh_dashboard(self) -> None:
        """Ana paneldeki istatistikleri, öğrenci listesini ve işlem günlüğünü yeniler."""
        summary = self.repo.get_summary()
        self.var_total.set(str(summary["total"]))
        self.var_avg.set(f"{summary['overall_avg']:.2f}")
        self.var_passed.set(str(summary["passed"]))
        self.var_failed.set(str(summary["failed"]))
        self.var_pass_rate.set(f"Başarı Oranı: %{summary['pass_rate']:.1f}")

        dirty_text = " • Kaydedilmemiş değişiklikler var" if self.repo.dirty else " • Tüm değişiklikler kaydedildi"
        self.var_file_status.set(f"Aktif Dosya: {self.current_file}{dirty_text}")

        self.listbox_students.delete(0, tk.END)
        for student in self.repo.get_all():
            line = (
                f"{student.student_no} | {student.full_name} — {student.course} "
                f"[Ort: {student.average:.2f} | {student.letter_grade} | {student.status}]"
            )
            self.listbox_students.insert(tk.END, line)

        self.listbox_log.delete(0, tk.END)
        for entry in self.repo.activity_log:
            self.listbox_log.insert(tk.END, entry)

    def _get_selected_quick_student_no(self) -> Optional[str]:
        selection = self.listbox_students.curselection()
        if not selection:
            messagebox.showwarning(
                "Seçim Yapılmadı",
                "Lütfen Kayıtlı Öğrenciler listesinden bir öğrenci seçiniz.",
                parent=self,
            )
            return None
        row_text = str(self.listbox_students.get(selection[0]))
        return row_text.split("|", 1)[0].strip()

    def _open_selected_quick_detail(self) -> None:
        student_no = self._get_selected_quick_student_no()
        if student_no:
            self.open_student_detail(student_no)

    def _edit_selected_quick(self) -> None:
        student_no = self._get_selected_quick_student_no()
        if student_no:
            self.open_student_form(student_no)

    def open_student_form(self, edit_student_no: Optional[str] = None) -> StudentFormWindow:
        """Öğrenci kayıt veya güncelleme penceresini açar."""
        if self._form_window is not None and self._form_window.winfo_exists():
            self._form_window.destroy()
        self._form_window = StudentFormWindow(self, self.repo, edit_student_no=edit_student_no)
        self._form_window.lift()
        return self._form_window

    def open_student_list(self) -> StudentListWindow:
        """Not ve öğrenci listesi penceresini açar veya öne getirir."""
        if self._list_window is not None and self._list_window.winfo_exists():
            self._list_window.lift()
            self._list_window.focus_force()
            return self._list_window
        self._list_window = StudentListWindow(
            self,
            self.repo,
            on_open_form=self.open_student_form,
            on_open_detail=self.open_student_detail,
        )
        self._list_window.lift()
        return self._list_window

    def open_student_detail(self, student_no: str) -> StudentDetailWindow:
        """Seçili öğrencinin karne penceresini açar."""
        existing = self._detail_windows.get(student_no)
        if existing is not None and existing.winfo_exists():
            existing.lift()
            existing.focus_force()
            return existing
        win = StudentDetailWindow(
            self,
            self.repo,
            student_no=student_no,
            on_edit=self.open_student_form,
        )
        self._detail_windows[student_no] = win
        win.lift()
        return win

    def open_json_file(self) -> None:
        """Kullanıcıdan JSON dosyası seçmesini ister ve verileri yükler."""
        path = filedialog.askopenfilename(
            parent=self,
            title="Öğrenci Kayıt Dosyası Aç (JSON)",
            filetypes=[("JSON Dosyaları", "*.json"), ("Tüm Dosyalar", "*.*")],
            initialdir=str(self.current_file.parent),
        )
        if not path:
            return
        try:
            students = load_students_json(path)
            self.current_file = Path(path)
            self.repo.replace_all(students, source_label=self.current_file.name)
            messagebox.showinfo(
                "Dosya Yüklendi",
                f"{len(students)} öğrenci kaydı başarıyla yüklendi.",
                parent=self,
            )
        except ValueError as exc:
            messagebox.showerror("Dosya Okuma Hatası", str(exc), parent=self)

    def save_current_file(self) -> bool:
        """Mevcut JSON dosyasına tüm öğrenci kayıtlarını kaydeder."""
        try:
            save_students_json(self.current_file, self.repo.get_all())
            self.repo.dirty = False
            self.refresh_dashboard()
            messagebox.showinfo(
                "Kaydedildi",
                f"{len(self.repo.get_all())} kayıt dosyaya kaydedildi:\n{self.current_file}",
                parent=self,
            )
            return True
        except ValueError as exc:
            messagebox.showerror("Kaydetme Hatası", str(exc), parent=self)
            return False

    def save_as_json_file(self) -> None:
        """Kayıtları yeni bir JSON dosyasına kaydeder."""
        path = filedialog.asksaveasfilename(
            parent=self,
            title="JSON Olarak Farklı Kaydet",
            defaultextension=".json",
            filetypes=[("JSON Dosyaları", "*.json"), ("Tüm Dosyalar", "*.*")],
            initialdir=str(self.current_file.parent),
            initialfile=self.current_file.name,
        )
        if not path:
            return
        self.current_file = Path(path)
        self.save_current_file()

    def import_csv_file(self) -> None:
        """CSV dosyasından kayıtları içe aktarır."""
        path = filedialog.askopenfilename(
            parent=self,
            title="CSV Dosyasından İçe Aktar",
            filetypes=[("CSV Dosyaları", "*.csv"), ("Tüm Dosyalar", "*.*")],
            initialdir=str(self.current_file.parent),
        )
        if not path:
            return
        try:
            students = import_students_csv(path)
            self.repo.replace_all(students, source_label=Path(path).name)
            self.repo.dirty = True
            self.refresh_dashboard()
            messagebox.showinfo(
                "CSV İçe Aktarıldı",
                f"{len(students)} öğrenci kaydı içe aktarıldı.",
                parent=self,
            )
        except ValueError as exc:
            messagebox.showerror("CSV İçe Aktarma Hatası", str(exc), parent=self)

    def export_csv_file(self) -> None:
        """Tüm kayıtları CSV dosyasına aktarır."""
        students = self.repo.get_all()
        if not students:
            messagebox.showwarning("Veri Yok", "Dışa aktarılacak öğrenci kaydı bulunmuyor.", parent=self)
            return
        path = filedialog.asksaveasfilename(
            parent=self,
            title="Tüm Kayıtları CSV Olarak Dışa Aktar",
            defaultextension=".csv",
            filetypes=[("CSV Dosyaları", "*.csv"), ("Tüm Dosyalar", "*.*")],
            initialdir=str(self.current_file.parent),
            initialfile="ogrenci_notlari.csv",
        )
        if not path:
            return
        try:
            export_students_csv(path, students)
            messagebox.showinfo("CSV Oluşturuldu", f"Kayıtlar başarıyla dışa aktarıldı:\n{path}", parent=self)
        except ValueError as exc:
            messagebox.showerror("CSV Hatası", str(exc), parent=self)

    def show_guide(self) -> None:
        """Kısa kullanım kılavuzunu gösterir."""
        messagebox.showinfo(
            "Kullanım Kılavuzu",
            "1. 'Öğrenci Kayıt Ekranı' ile yeni öğrenci ekleyin veya mevcut kaydı güncelleyin.\n"
            "2. 'Not ve Öğrenci Listesi' ile tüm kayıtları bölüm, durum ve arama filtresine göre inceleyin.\n"
            "3. Tabloda veya Ana Ekrandaki listede bir öğrenciye çift tıklayarak Karne/Detay ekranını açın.\n"
            "4. Dosya menüsünden JSON açma/kaydetme ve CSV içe/dışa aktarma işlemlerini kullanabilirsiniz.\n"
            "Not Hesaplama: Ortalama = Vize × 0.40 + Final × 0.60 (Devam yoksa DZ ile kalır).",
            parent=self,
        )

    def show_about(self) -> None:
        """Proje hakkında bilgi penceresini açar."""
        messagebox.showinfo(
            "Hakkında",
            "Öğrenci Kayıt ve Not Takip Sistemi\n"
            "Ders: 2415G2002 Görsel Programlama (Python + Tkinter)\n"
            "Dönem: 2026-2027 Güz Dönemi\n"
            "Özellikler: Çoklu form (4 ekran), veri doğrulama, JSON/CSV dosya işlemleri.",
            parent=self,
        )

    def exit_application(self) -> None:
        """Kaydedilmemiş değişiklik varsa kullanıcıya sorarak uygulamayı kapatır."""
        if self.repo.dirty:
            answer = messagebox.askyesnocancel(
                "Çıkış Onayı",
                "Kaydedilmemiş değişiklikler bulunuyor. Çıkmadan önce kaydetmek ister misiniz?",
                parent=self,
            )
            if answer is None:
                return
            if answer is True and not self.save_current_file():
                return
        self.destroy()
