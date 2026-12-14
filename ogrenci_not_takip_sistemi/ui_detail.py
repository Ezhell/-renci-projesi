"""Ekran 4: Öğrenci Karne ve Başarı Analizi Ekranı (Toplevel)."""

from __future__ import annotations

import tkinter as tk
from tkinter import ttk
from typing import Callable, Optional

from models import StudentRepository
import theme


class StudentDetailWindow(tk.Toplevel):
    """Seçilen öğrencinin karne dökümünü ve sınıf karşılaştırmasını gösterir."""

    def __init__(
        self,
        master: tk.Misc,
        repo: StudentRepository,
        student_no: str,
        on_edit: Optional[Callable[[str], None]] = None,
    ) -> None:
        super().__init__(master)
        self.repo = repo
        self.student_no = student_no
        self.on_edit = on_edit

        self.title(f"Öğrenci Karnesi - {student_no}")
        self.geometry("620x720")
        self.minsize(580, 680)
        self.configure(bg=theme.BG_APP)
        self.transient(master)

        self._fields: dict[str, tk.StringVar] = {
            "no": tk.StringVar(),
            "name": tk.StringVar(),
            "dept": tk.StringVar(),
            "course": tk.StringVar(),
            "edu": tk.StringVar(),
            "attendance": tk.StringVar(),
            "midterm": tk.StringVar(),
            "final": tk.StringVar(),
            "average": tk.StringVar(),
            "letter": tk.StringVar(),
            "status": tk.StringVar(),
            "comparison": tk.StringVar(),
        }

        self._build_ui()
        self.repo.subscribe(self.refresh)
        self.refresh()
        self.protocol("WM_DELETE_WINDOW", self._on_close)

    def _build_ui(self) -> None:
        header = tk.Frame(self, bg=theme.BG_HEADER, padx=18, pady=12)
        header.pack(fill="x")
        tk.Label(
            header,
            text="Öğrenci Ders Karnesi ve Not Analizi",
            font=theme.FONT_TITLE,
            bg=theme.BG_HEADER,
            fg="#FFFFFF",
        ).pack(anchor="w")
        tk.Label(
            header,
            text="Liste veya Ana Panelden aktarılan öğrencinin ayrıntılı başarı özeti",
            font=theme.FONT_SUBTITLE,
            bg=theme.BG_HEADER,
            fg="#CBD5E1",
            wraplength=560,
            justify="left",
        ).pack(anchor="w", pady=(2, 0))

        body = ttk.Frame(self, style="App.TFrame", padding=16)
        body.pack(fill="both", expand=True)

        card = tk.Frame(
            body,
            bg=theme.BG_CARD,
            highlightbackground=theme.BORDER,
            highlightthickness=1,
            padx=18,
            pady=14,
        )
        card.pack(fill="both", expand=True)
        card.columnconfigure(1, weight=1)

        rows = [
            ("Öğrenci Numarası:", "no"),
            ("Ad Soyad:", "name"),
            ("Bölüm:", "dept"),
            ("Ders:", "course"),
            ("Öğrenim Türü:", "edu"),
            ("Devam Durumu:", "attendance"),
            ("Vize Notu (%40):", "midterm"),
            ("Final Notu (%60):", "final"),
            ("Ağırlıklı Ortalama:", "average"),
            ("Harf Notu:", "letter"),
            ("Sonuç:", "status"),
        ]

        self.status_value_label: Optional[tk.Label] = None
        for idx, (label_text, key) in enumerate(rows):
            tk.Label(
                card,
                text=label_text,
                font=theme.FONT_BODY_BOLD,
                bg=theme.BG_CARD,
                fg=theme.TEXT_MUTED,
            ).grid(row=idx, column=0, sticky="w", pady=3, padx=(0, 14))

            lbl_val = tk.Label(
                card,
                textvariable=self._fields[key],
                font=theme.FONT_BODY_BOLD if key in {"average", "letter", "status"} else theme.FONT_BODY,
                bg=theme.BG_CARD,
                fg=theme.TEXT_PRIMARY,
            )
            lbl_val.grid(row=idx, column=1, sticky="w", pady=3)
            if key == "status":
                self.status_value_label = lbl_val

        # Karşılaştırma kutusu
        comp_box = tk.Frame(
            card,
            bg="#F8FAFC",
            highlightbackground=theme.BORDER,
            highlightthickness=1,
            padx=12,
            pady=10,
        )
        comp_box.grid(row=len(rows), column=0, columnspan=2, sticky="ew", pady=(12, 10))
        tk.Label(
            comp_box,
            textvariable=self._fields["comparison"],
            font=theme.FONT_BODY,
            bg="#F8FAFC",
            fg=theme.BG_HEADER,
            justify="left",
            wraplength=430,
        ).pack(anchor="w")

        btn_row = tk.Frame(card, bg=theme.BG_CARD)
        btn_row.grid(row=len(rows) + 1, column=0, columnspan=2, sticky="ew", pady=(4, 0))

        ttk.Button(
            btn_row,
            text="Bu Kaydı Düzenle",
            style="Primary.TButton",
            command=self._edit_current,
        ).pack(side="left", padx=(0, 8))

        ttk.Button(
            btn_row,
            text="Kapat",
            style="Secondary.TButton",
            command=self._on_close,
        ).pack(side="right")

    def refresh(self) -> None:
        """Depodaki güncel verilerle karne alanlarını yeniler."""
        if not self.winfo_exists():
            return
        student = self.repo.get_by_no(self.student_no)
        if student is None:
            self._on_close()
            return

        self._fields["no"].set(student.student_no)
        self._fields["name"].set(student.full_name)
        self._fields["dept"].set(student.department)
        self._fields["course"].set(student.course)
        self._fields["edu"].set(student.education_type)
        self._fields["attendance"].set("Devam Sağlandı" if student.attendance_ok else "Devamsız")
        self._fields["midterm"].set(f"{student.midterm:.2f}  (Katkı: {student.midterm * 0.4:.2f})")
        self._fields["final"].set(f"{student.final:.2f}  (Katkı: {student.final * 0.6:.2f})")
        self._fields["average"].set(f"{student.average:.2f}")
        self._fields["letter"].set(student.letter_grade)
        self._fields["status"].set(student.status)

        if self.status_value_label is not None:
            self.status_value_label.configure(
                fg=theme.SUCCESS if student.is_passed else theme.DANGER
            )

        summary = self.repo.get_summary()
        overall_avg = float(summary["overall_avg"])
        dept_avg = self.repo.get_department_average(student.department)
        diff = round(student.average - overall_avg, 2)
        diff_text = f"+{diff:.2f} puan üstünde" if diff >= 0 else f"{diff:.2f} puan altında"
        self._fields["comparison"].set(
            f"Genel Sınıf Ortalaması: {overall_avg:.2f} (Öğrenci: {diff_text})\n"
            f"Bölüm Ortalaması ({student.department}): {dept_avg:.2f}"
        )

    def _edit_current(self) -> None:
        if self.on_edit is not None:
            self.on_edit(self.student_no)

    def _on_close(self) -> None:
        self.repo.unsubscribe(self.refresh)
        if self.winfo_exists():
            self.destroy()
