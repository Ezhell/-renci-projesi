"""Ekran 2: Öğrenci Kayıt ve Güncelleme Formu (Toplevel)."""

from __future__ import annotations

import tkinter as tk
from tkinter import messagebox, ttk
from typing import Optional

from models import (
    DEPARTMENTS,
    EDUCATION_TYPES,
    Student,
    StudentRepository,
    validate_student_fields,
)
import theme


class StudentFormWindow(tk.Toplevel):
    """Yeni öğrenci ekleme ve mevcut öğrenci kaydını düzenleme penceresi."""

    def __init__(
        self,
        master: tk.Misc,
        repo: StudentRepository,
        edit_student_no: Optional[str] = None,
    ) -> None:
        super().__init__(master)
        self.repo = repo
        self.edit_student_no = edit_student_no
        self._is_edit_mode = edit_student_no is not None

        title_text = "Öğrenci Kaydı Güncelle" if self._is_edit_mode else "Yeni Öğrenci Kaydı"
        self.title(f"{title_text} - Öğrenci Not Takip")
        self.geometry("740x710")
        self.minsize(680, 660)
        self.configure(bg=theme.BG_APP)
        self.transient(master)

        self.var_no = tk.StringVar()
        self.var_name = tk.StringVar()
        self.var_dept = tk.StringVar()
        self.var_edu = tk.StringVar(value=EDUCATION_TYPES[0])
        self.var_attendance = tk.BooleanVar(value=True)
        self.var_midterm = tk.StringVar()
        self.var_final = tk.StringVar()

        self.var_preview_avg = tk.StringVar(value="Ortalama: --")
        self.var_preview_letter = tk.StringVar(value="Harf Notu: --")
        self.var_preview_status = tk.StringVar(value="Durum: Hesaplanmadı")

        self._build_ui()
        self._load_initial_data()
        self.protocol("WM_DELETE_WINDOW", self.destroy)

    def _build_ui(self) -> None:
        header = tk.Frame(self, bg=theme.BG_HEADER, padx=18, pady=12)
        header.pack(fill="x")
        heading = "Öğrenci Bilgilerini Güncelle" if self._is_edit_mode else "Yeni Öğrenci Kayıt Formu"
        tk.Label(
            header,
            text=heading,
            font=theme.FONT_TITLE,
            bg=theme.BG_HEADER,
            fg="#FFFFFF",
        ).pack(anchor="w")
        tk.Label(
            header,
            text="Tüm alanları doldurunuz. Vize (%40) ve Final (%60) üzerinden ortalama otomatik hesaplanır.",
            font=theme.FONT_SUBTITLE,
            bg=theme.BG_HEADER,
            fg="#CBD5E1",
            wraplength=680,
            justify="left",
        ).pack(anchor="w", pady=(2, 0))

        container = ttk.Frame(self, style="App.TFrame", padding=16)
        container.pack(fill="both", expand=True)

        card = tk.Frame(
            container,
            bg=theme.BG_CARD,
            highlightbackground=theme.BORDER,
            highlightthickness=1,
            padx=18,
            pady=16,
        )
        card.pack(fill="both", expand=True)
        card.columnconfigure(1, weight=1)

        # Öğrenci No
        ttk.Label(card, text="Öğrenci Numarası:", style="Card.TLabel").grid(
            row=0, column=0, sticky="w", pady=6, padx=(0, 12)
        )
        self.entry_no = ttk.Entry(card, textvariable=self.var_no, font=theme.FONT_BODY)
        self.entry_no.grid(row=0, column=1, sticky="ew", pady=6)

        # Ad Soyad
        ttk.Label(card, text="Ad Soyad:", style="Card.TLabel").grid(
            row=1, column=0, sticky="w", pady=6, padx=(0, 12)
        )
        self.entry_name = ttk.Entry(card, textvariable=self.var_name, font=theme.FONT_BODY)
        self.entry_name.grid(row=1, column=1, sticky="ew", pady=6)

        # Bölüm (Combobox)
        ttk.Label(card, text="Bölüm:", style="Card.TLabel").grid(
            row=2, column=0, sticky="w", pady=6, padx=(0, 12)
        )
        self.combo_dept = ttk.Combobox(
            card,
            textvariable=self.var_dept,
            values=list(DEPARTMENTS.keys()),
            state="readonly",
            font=theme.FONT_BODY,
        )
        self.combo_dept.grid(row=2, column=1, sticky="ew", pady=6)
        self.combo_dept.bind("<<ComboboxSelected>>", self._on_department_changed)

        # Ders (Listbox)
        ttk.Label(card, text="Ders Seçimi:", style="Card.TLabel").grid(
            row=3, column=0, sticky="nw", pady=6, padx=(0, 12)
        )
        course_frame = tk.Frame(card, bg=theme.BG_CARD)
        course_frame.grid(row=3, column=1, sticky="ew", pady=6)
        course_frame.columnconfigure(0, weight=1)

        self.listbox_course = tk.Listbox(
            course_frame,
            height=5,
            exportselection=False,
            font=theme.FONT_BODY,
            relief="solid",
            bd=1,
            selectbackground=theme.ACCENT,
            selectforeground="#FFFFFF",
        )
        self.listbox_course.grid(row=0, column=0, sticky="ew")
        course_scroll = ttk.Scrollbar(course_frame, orient="vertical", command=self.listbox_course.yview)
        course_scroll.grid(row=0, column=1, sticky="ns")
        self.listbox_course.configure(yscrollcommand=course_scroll.set)

        # Öğrenim Türü (Radiobutton)
        ttk.Label(card, text="Öğrenim Türü:", style="Card.TLabel").grid(
            row=4, column=0, sticky="w", pady=6, padx=(0, 12)
        )
        edu_frame = tk.Frame(card, bg=theme.BG_CARD)
        edu_frame.grid(row=4, column=1, sticky="w", pady=6)
        for edu_type in EDUCATION_TYPES:
            ttk.Radiobutton(
                edu_frame,
                text=edu_type,
                value=edu_type,
                variable=self.var_edu,
            ).pack(side="left", padx=(0, 16))

        # Devam Durumu (Checkbutton)
        ttk.Label(card, text="Devam Şartı:", style="Card.TLabel").grid(
            row=5, column=0, sticky="w", pady=6, padx=(0, 12)
        )
        self.chk_attendance = ttk.Checkbutton(
            card,
            text="Devam zorunluluğu sağlandı (işaretli değilse DZ ile kalır)",
            variable=self.var_attendance,
            command=self._update_live_preview,
        )
        self.chk_attendance.grid(row=5, column=1, sticky="w", pady=6)

        # Vize ve Final Notları
        grades_frame = tk.Frame(card, bg=theme.BG_CARD)
        grades_frame.grid(row=6, column=0, columnspan=2, sticky="ew", pady=(10, 6))
        grades_frame.columnconfigure(1, weight=1)
        grades_frame.columnconfigure(3, weight=1)

        ttk.Label(grades_frame, text="Vize Notu (0-100):", style="Card.TLabel").grid(
            row=0, column=0, sticky="w", padx=(0, 8)
        )
        self.entry_midterm = ttk.Entry(grades_frame, textvariable=self.var_midterm, font=theme.FONT_BODY)
        self.entry_midterm.grid(row=0, column=1, sticky="ew", padx=(0, 16))

        ttk.Label(grades_frame, text="Final Notu (0-100):", style="Card.TLabel").grid(
            row=0, column=2, sticky="w", padx=(0, 8)
        )
        self.entry_final = ttk.Entry(grades_frame, textvariable=self.var_final, font=theme.FONT_BODY)
        self.entry_final.grid(row=0, column=3, sticky="ew")

        self.entry_midterm.bind("<KeyRelease>", lambda _e: self._update_live_preview())
        self.entry_final.bind("<KeyRelease>", lambda _e: self._update_live_preview())

        # Önizleme Kutusu
        preview_box = tk.Frame(
            card,
            bg="#EFF6FF",
            highlightbackground="#BFDBFE",
            highlightthickness=1,
            padx=12,
            pady=10,
        )
        preview_box.grid(row=7, column=0, columnspan=2, sticky="ew", pady=(10, 12))

        tk.Label(
            preview_box,
            textvariable=self.var_preview_avg,
            font=theme.FONT_BODY_BOLD,
            bg="#EFF6FF",
            fg=theme.BG_HEADER,
        ).pack(side="left", padx=(0, 18))
        tk.Label(
            preview_box,
            textvariable=self.var_preview_letter,
            font=theme.FONT_BODY_BOLD,
            bg="#EFF6FF",
            fg=theme.BG_HEADER,
        ).pack(side="left", padx=(0, 18))
        self.lbl_preview_status = tk.Label(
            preview_box,
            textvariable=self.var_preview_status,
            font=theme.FONT_BODY_BOLD,
            bg="#EFF6FF",
            fg=theme.TEXT_MUTED,
        )
        self.lbl_preview_status.pack(side="left")

        # Butonlar
        btn_frame = tk.Frame(card, bg=theme.BG_CARD)
        btn_frame.grid(row=8, column=0, columnspan=2, sticky="ew", pady=(6, 0))

        save_text = "Güncellemeyi Kaydet" if self._is_edit_mode else "Öğrenciyi Kaydet"
        ttk.Button(
            btn_frame,
            text=save_text,
            style="Primary.TButton",
            command=self.save_student,
        ).pack(side="left", padx=(0, 8))

        ttk.Button(
            btn_frame,
            text="Ortalama Hesapla",
            style="Secondary.TButton",
            command=self._preview_with_feedback,
        ).pack(side="left", padx=(0, 8))

        ttk.Button(
            btn_frame,
            text="Formu Temizle",
            style="Secondary.TButton",
            command=self.clear_form,
        ).pack(side="left", padx=(0, 8))

        ttk.Button(
            btn_frame,
            text="Kapat",
            style="Secondary.TButton",
            command=self.destroy,
        ).pack(side="right")

    def _populate_courses(self, department: str, selected_course: Optional[str] = None) -> None:
        self.listbox_course.delete(0, tk.END)
        courses = DEPARTMENTS.get(department, [])
        for course in courses:
            self.listbox_course.insert(tk.END, course)

        if selected_course and selected_course in courses:
            idx = courses.index(selected_course)
            self.listbox_course.selection_set(idx)
            self.listbox_course.see(idx)
        elif courses:
            self.listbox_course.selection_set(0)

    def _on_department_changed(self, _event: Optional[tk.Event] = None) -> None:
        self._populate_courses(self.var_dept.get())

    def _get_selected_course(self) -> str:
        sel = self.listbox_course.curselection()
        if not sel:
            return ""
        return str(self.listbox_course.get(sel[0]))

    def _load_initial_data(self) -> None:
        if self._is_edit_mode and self.edit_student_no:
            student = self.repo.get_by_no(self.edit_student_no)
            if student is None:
                messagebox.showerror("Hata", "Düzenlenecek öğrenci kaydı bulunamadı.", parent=self)
                self.destroy()
                return
            self.var_no.set(student.student_no)
            self.var_name.set(student.full_name)
            self.var_dept.set(student.department)
            self._populate_courses(student.department, selected_course=student.course)
            self.var_edu.set(student.education_type)
            self.var_attendance.set(student.attendance_ok)
            self.var_midterm.set(f"{student.midterm:g}")
            self.var_final.set(f"{student.final:g}")
            self._update_live_preview()
        else:
            first_dept = next(iter(DEPARTMENTS.keys()))
            self.var_dept.set(first_dept)
            self._populate_courses(first_dept)
            self.entry_no.focus_set()

    def _update_live_preview(self) -> None:
        mid_raw = self.var_midterm.get().strip().replace(",", ".")
        fin_raw = self.var_final.get().strip().replace(",", ".")
        if not mid_raw or not fin_raw:
            self.var_preview_avg.set("Ortalama: --")
            self.var_preview_letter.set("Harf Notu: --")
            self.var_preview_status.set("Durum: Not bekleniyor")
            self.lbl_preview_status.configure(fg=theme.TEXT_MUTED)
            return

        try:
            mid = float(mid_raw)
            fin = float(fin_raw)
            if not (0 <= mid <= 100 and 0 <= fin <= 100):
                raise ValueError("Aralık dışı")
            temp = Student(
                student_no="00000",
                full_name="Önizleme",
                department=self.var_dept.get() or "Bilgisayar Mühendisliği",
                course=self._get_selected_course() or "Görsel Programlama",
                education_type=self.var_edu.get(),
                attendance_ok=self.var_attendance.get(),
                midterm=mid,
                final=fin,
            )
            self.var_preview_avg.set(f"Ortalama: {temp.average:.2f}")
            self.var_preview_letter.set(f"Harf Notu: {temp.letter_grade}")
            self.var_preview_status.set(f"Durum: {temp.status}")
            self.lbl_preview_status.configure(
                fg=theme.SUCCESS if temp.is_passed else theme.DANGER
            )
        except ValueError:
            self.var_preview_avg.set("Ortalama: Geçersiz")
            self.var_preview_letter.set("Harf Notu: --")
            self.var_preview_status.set("Durum: 0-100 arası sayı giriniz")
            self.lbl_preview_status.configure(fg=theme.WARNING)

    def _preview_with_feedback(self) -> None:
        try:
            student = validate_student_fields(
                student_no=self.var_no.get() or "241500000",
                full_name=self.var_name.get() or "Örnek Öğrenci",
                department=self.var_dept.get(),
                course=self._get_selected_course(),
                education_type=self.var_edu.get(),
                attendance_ok=self.var_attendance.get(),
                midterm_raw=self.var_midterm.get(),
                final_raw=self.var_final.get(),
            )
        except ValueError as exc:
            messagebox.showwarning("Not Hesaplama Uyarısı", str(exc), parent=self)
            return

        self._update_live_preview()
        messagebox.showinfo(
            "Not Hesaplama Sonucu",
            f"Vize (%40): {student.midterm:.2f}\n"
            f"Final (%60): {student.final:.2f}\n"
            f"Ağırlıklı Ortalama: {student.average:.2f}\n"
            f"Harf Notu: {student.letter_grade}\n"
            f"Durum: {student.status}",
            parent=self,
        )

    def clear_form(self) -> None:
        """Form alanlarını varsayılan değerlere sıfırlar."""
        if not self._is_edit_mode:
            self.var_no.set("")
        self.var_name.set("")
        first_dept = next(iter(DEPARTMENTS.keys()))
        self.var_dept.set(first_dept)
        self._populate_courses(first_dept)
        self.var_edu.set(EDUCATION_TYPES[0])
        self.var_attendance.set(True)
        self.var_midterm.set("")
        self.var_final.set("")
        self._update_live_preview()

    def save_student(self) -> None:
        """Girilen bilgileri doğrular ve veri deposuna kaydeder."""
        try:
            student = validate_student_fields(
                student_no=self.var_no.get(),
                full_name=self.var_name.get(),
                department=self.var_dept.get(),
                course=self._get_selected_course(),
                education_type=self.var_edu.get(),
                attendance_ok=self.var_attendance.get(),
                midterm_raw=self.var_midterm.get(),
                final_raw=self.var_final.get(),
            )
            if self._is_edit_mode and self.edit_student_no is not None:
                self.repo.update_student(self.edit_student_no, student)
                self.edit_student_no = student.student_no
                messagebox.showinfo(
                    "Güncelleme Başarılı",
                    f"{student.full_name} ({student.student_no}) kaydı güncellendi.\n"
                    f"Ortalama: {student.average:.2f} | Durum: {student.status}",
                    parent=self,
                )
                self.destroy()
            else:
                self.repo.add_student(student)
                messagebox.showinfo(
                    "Kayıt Başarılı",
                    f"{student.full_name} ({student.student_no}) sisteme eklendi.\n"
                    f"Ortalama: {student.average:.2f} | Harf: {student.letter_grade} | Durum: {student.status}",
                    parent=self,
                )
                self.clear_form()
                self.entry_no.focus_set()
        except ValueError as exc:
            messagebox.showerror("Doğrulama Hatası", str(exc), parent=self)
