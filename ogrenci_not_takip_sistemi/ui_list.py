"""Ekran 3: Öğrenci ve Not Listesi Ekranı (Toplevel + Treeview)."""

from __future__ import annotations

import tkinter as tk
from tkinter import filedialog, messagebox, ttk
from typing import Callable, Optional

from models import DEPARTMENTS, StudentRepository
from storage import export_students_csv
import theme


class StudentListWindow(tk.Toplevel):
    """Öğrenci kayıtlarını Treeview tablosunda listeler, filtreler ve yönetir."""

    def __init__(
        self,
        master: tk.Misc,
        repo: StudentRepository,
        on_open_form: Callable[[Optional[str]], None],
        on_open_detail: Callable[[str], None],
    ) -> None:
        super().__init__(master)
        self.repo = repo
        self.on_open_form = on_open_form
        self.on_open_detail = on_open_detail

        self.title("Not ve Öğrenci Listesi - Öğrenci Not Takip")
        self.geometry("1320x700")
        self.minsize(1100, 580)
        self.configure(bg=theme.BG_APP)
        self.transient(master)

        self.var_search = tk.StringVar()
        self.var_dept_filter = tk.StringVar(value="Tümü")
        self.var_status_filter = tk.StringVar(value="Tümü")
        self.var_footer = tk.StringVar(value="Kayıtlar yükleniyor...")

        self._sort_col: Optional[str] = None
        self._sort_reverse: bool = False

        self._build_ui()
        self.repo.subscribe(self.refresh_table)
        self.refresh_table()
        self.protocol("WM_DELETE_WINDOW", self._on_close)

    def _build_ui(self) -> None:
        header = tk.Frame(self, bg=theme.BG_HEADER, padx=18, pady=12)
        header.pack(fill="x")
        tk.Label(
            header,
            text="Not ve Öğrenci Listesi",
            font=theme.FONT_TITLE,
            bg=theme.BG_HEADER,
            fg="#FFFFFF",
        ).pack(anchor="w")
        tk.Label(
            header,
            text="Kayıtları filtreleyin, sütun başlıklarına tıklayarak sıralayın veya çift tıklayarak karne açın.",
            font=theme.FONT_SUBTITLE,
            bg=theme.BG_HEADER,
            fg="#CBD5E1",
        ).pack(anchor="w", pady=(2, 0))

        body = ttk.Frame(self, style="App.TFrame", padding=14)
        body.pack(fill="both", expand=True)

        # Filtre Çubuğu
        filter_card = tk.Frame(
            body,
            bg=theme.BG_CARD,
            highlightbackground=theme.BORDER,
            highlightthickness=1,
            padx=12,
            pady=10,
        )
        filter_card.pack(fill="x", pady=(0, 10))

        tk.Label(filter_card, text="Ara (No / Ad / Ders):", bg=theme.BG_CARD, font=theme.FONT_BODY).pack(
            side="left", padx=(0, 6)
        )
        entry_search = ttk.Entry(filter_card, textvariable=self.var_search, width=22, font=theme.FONT_BODY)
        entry_search.pack(side="left", padx=(0, 14))
        entry_search.bind("<KeyRelease>", lambda _e: self.refresh_table())

        tk.Label(filter_card, text="Bölüm:", bg=theme.BG_CARD, font=theme.FONT_BODY).pack(
            side="left", padx=(0, 6)
        )
        combo_dept = ttk.Combobox(
            filter_card,
            textvariable=self.var_dept_filter,
            values=["Tümü"] + list(DEPARTMENTS.keys()),
            state="readonly",
            width=24,
            font=theme.FONT_BODY,
        )
        combo_dept.pack(side="left", padx=(0, 14))
        combo_dept.bind("<<ComboboxSelected>>", lambda _e: self.refresh_table())

        tk.Label(filter_card, text="Durum:", bg=theme.BG_CARD, font=theme.FONT_BODY).pack(
            side="left", padx=(0, 6)
        )
        for status_opt in ("Tümü", "Geçti", "Kaldı"):
            ttk.Radiobutton(
                filter_card,
                text=status_opt,
                value=status_opt,
                variable=self.var_status_filter,
                command=self.refresh_table,
            ).pack(side="left", padx=(0, 8))

        ttk.Button(
            filter_card,
            text="Filtreyi Temizle",
            style="Secondary.TButton",
            command=self._reset_filters,
        ).pack(side="right")

        # Tablo (Treeview)
        table_card = tk.Frame(
            body,
            bg=theme.BG_CARD,
            highlightbackground=theme.BORDER,
            highlightthickness=1,
            padx=8,
            pady=8,
        )
        table_card.pack(fill="both", expand=True)
        table_card.rowconfigure(0, weight=1)
        table_card.columnconfigure(0, weight=1)

        columns = (
            "student_no",
            "full_name",
            "department",
            "course",
            "education_type",
            "attendance",
            "midterm",
            "final",
            "average",
            "letter",
            "status",
        )
        self.tree = ttk.Treeview(table_card, columns=columns, show="headings", selectmode="browse")

        headings = {
            "student_no": ("Öğrenci No", 118, "center"),
            "full_name": ("Ad Soyad", 145, "w"),
            "department": ("Bölüm", 195, "w"),
            "course": ("Ders", 175, "w"),
            "education_type": ("Öğrenim", 125, "center"),
            "attendance": ("Devam", 75, "center"),
            "midterm": ("Vize", 65, "center"),
            "final": ("Final", 65, "center"),
            "average": ("Ortalama", 98, "center"),
            "letter": ("Harf", 60, "center"),
            "status": ("Durum", 140, "center"),
        }

        for col_id, (title, width, anchor) in headings.items():
            self.tree.heading(col_id, text=title, command=lambda c=col_id: self._sort_by(c))
            self.tree.column(col_id, width=width, minwidth=50, anchor=anchor)

        self.tree.tag_configure("passed", background="#F0FDF4", foreground="#14532D")
        self.tree.tag_configure("failed", background="#FEF2F2", foreground="#7F1D1D")

        y_scroll = ttk.Scrollbar(table_card, orient="vertical", command=self.tree.yview)
        x_scroll = ttk.Scrollbar(table_card, orient="horizontal", command=self.tree.xview)
        self.tree.configure(yscrollcommand=y_scroll.set, xscrollcommand=x_scroll.set)

        self.tree.grid(row=0, column=0, sticky="nsew")
        y_scroll.grid(row=0, column=1, sticky="ns")
        x_scroll.grid(row=1, column=0, sticky="ew")

        self.tree.bind("<Double-1>", lambda _e: self._open_selected_detail())

        tk.Label(
            body,
            textvariable=self.var_footer,
            font=theme.FONT_SUBTITLE,
            bg=theme.BG_APP,
            fg=theme.TEXT_MUTED,
        ).pack(side="bottom", anchor="w", pady=(0, 4))

        # Alt İşlem Çubuğu
        action_bar = tk.Frame(body, bg=theme.BG_APP, pady=8)
        action_bar.pack(side="bottom", fill="x")

        ttk.Button(
            action_bar,
            text="+ Yeni Öğrenci Ekle",
            style="Primary.TButton",
            command=lambda: self.on_open_form(None),
        ).pack(side="left", padx=(0, 8))

        ttk.Button(
            action_bar,
            text="Seçiliyi Düzenle",
            style="Secondary.TButton",
            command=self._edit_selected,
        ).pack(side="left", padx=(0, 8))

        ttk.Button(
            action_bar,
            text="Karne / Detay Gör",
            style="Secondary.TButton",
            command=self._open_selected_detail,
        ).pack(side="left", padx=(0, 8))

        ttk.Button(
            action_bar,
            text="Seçiliyi Sil",
            style="Danger.TButton",
            command=self._delete_selected,
        ).pack(side="left", padx=(0, 8))

        ttk.Button(
            action_bar,
            text="CSV Dışa Aktar",
            style="Secondary.TButton",
            command=self._export_filtered_csv,
        ).pack(side="left", padx=(0, 8))

        ttk.Button(
            action_bar,
            text="Kapat",
            style="Secondary.TButton",
            command=self._on_close,
        ).pack(side="right")

    def _reset_filters(self) -> None:
        self.var_search.set("")
        self.var_dept_filter.set("Tümü")
        self.var_status_filter.set("Tümü")
        self.refresh_table()

    def _sort_by(self, col_id: str) -> None:
        if self._sort_col == col_id:
            self._sort_reverse = not self._sort_reverse
        else:
            self._sort_col = col_id
            self._sort_reverse = False
        self.refresh_table()

    def refresh_table(self) -> None:
        """Filtre ve sıralama seçeneklerine göre Treeview satırlarını günceller."""
        if not self.winfo_exists():
            return
        for row_id in self.tree.get_children():
            self.tree.delete(row_id)

        students = self.repo.filter_students(
            department=self.var_dept_filter.get(),
            status_filter=self.var_status_filter.get(),
            search_text=self.var_search.get(),
        )

        if self._sort_col:
            key_map = {
                "student_no": lambda s: s.student_no,
                "full_name": lambda s: s.full_name.lower(),
                "department": lambda s: s.department.lower(),
                "course": lambda s: s.course.lower(),
                "education_type": lambda s: s.education_type,
                "attendance": lambda s: s.attendance_ok,
                "midterm": lambda s: s.midterm,
                "final": lambda s: s.final,
                "average": lambda s: s.average,
                "letter": lambda s: s.letter_grade,
                "status": lambda s: s.status,
            }
            if self._sort_col in key_map:
                students.sort(key=key_map[self._sort_col], reverse=self._sort_reverse)

        for s in students:
            tag = "passed" if s.is_passed else "failed"
            self.tree.insert(
                "",
                "end",
                iid=s.student_no,
                values=(
                    s.student_no,
                    s.full_name,
                    s.department,
                    s.course,
                    s.education_type,
                    "Var" if s.attendance_ok else "Yok",
                    f"{s.midterm:.1f}",
                    f"{s.final:.1f}",
                    f"{s.average:.2f}",
                    s.letter_grade,
                    s.status,
                ),
                tags=(tag,),
            )

        if students:
            avg = sum(s.average for s in students) / len(students)
            passed = sum(1 for s in students if s.is_passed)
            self.var_footer.set(
                f"Gösterilen Kayıt: {len(students)} | Geçti: {passed} | Kaldı: {len(students) - passed} | "
                f"Filtre Ortalaması: {avg:.2f}"
            )
        else:
            self.var_footer.set("Gösterilecek öğrenci kaydı bulunamadı.")

    def _get_selected_student_no(self) -> Optional[str]:
        selected = self.tree.selection()
        if not selected:
            messagebox.showwarning("Seçim Yok", "Lütfen listeden bir öğrenci kaydı seçiniz.", parent=self)
            return None
        return str(selected[0])

    def _edit_selected(self) -> None:
        student_no = self._get_selected_student_no()
        if student_no:
            self.on_open_form(student_no)

    def _open_selected_detail(self) -> None:
        student_no = self._get_selected_student_no()
        if student_no:
            self.on_open_detail(student_no)

    def _delete_selected(self) -> None:
        student_no = self._get_selected_student_no()
        if not student_no:
            return
        student = self.repo.get_by_no(student_no)
        if student is None:
            return

        confirmed = messagebox.askyesno(
            "Silme Onayı",
            f"{student.student_no} - {student.full_name} kaydını silmek istediğinize emin misiniz?",
            parent=self,
        )
        if confirmed:
            self.repo.delete_student(student_no)
            messagebox.showinfo("Kayıt Silindi", f"{student.full_name} kaydı silindi.", parent=self)

    def _export_filtered_csv(self) -> None:
        students = self.repo.filter_students(
            department=self.var_dept_filter.get(),
            status_filter=self.var_status_filter.get(),
            search_text=self.var_search.get(),
        )
        if not students:
            messagebox.showwarning("Veri Yok", "Dışa aktarılacak kayıt bulunmuyor.", parent=self)
            return

        path = filedialog.asksaveasfilename(
            parent=self,
            title="CSV Olarak Dışa Aktar",
            defaultextension=".csv",
            filetypes=[("CSV Dosyaları", "*.csv"), ("Tüm Dosyalar", "*.*")],
            initialfile="ogrenci_notlari.csv",
        )
        if not path:
            return
        try:
            export_students_csv(path, students)
            messagebox.showinfo("Dışa Aktarım Tamam", f"{len(students)} kayıt CSV olarak kaydedildi:\n{path}", parent=self)
        except ValueError as exc:
            messagebox.showerror("Dosya Hatası", str(exc), parent=self)

    def _on_close(self) -> None:
        self.repo.unsubscribe(self.refresh_table)
        if self.winfo_exists():
            self.destroy()
