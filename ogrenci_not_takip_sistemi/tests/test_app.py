"""Öğrenci Kayıt ve Not Takip Sistemi için kapsamlı birim ve GUI testleri."""

from __future__ import annotations

from pathlib import Path
import sys
import tempfile
import unittest
from unittest.mock import patch

PROJECT_DIR = Path(__file__).resolve().parent.parent
if str(PROJECT_DIR) not in sys.path:
    sys.path.insert(0, str(PROJECT_DIR))

from models import Student, StudentRepository, validate_student_fields
from storage import (
    export_students_csv,
    get_sample_students,
    import_students_csv,
    load_students_json,
    save_students_json,
)
from ui_main import MainApplication


class TestStudentSystemCore(unittest.TestCase):
    """Veri modeli, doğrulama, filtreleme ve dosya işlemlerini test eder."""

    def test_01_add_student_and_grade_calculation(self) -> None:
        repo = StudentRepository()
        s_pass = validate_student_fields(
            "241501100",
            "Deniz Yurt",
            "Bilgisayar Mühendisliği",
            "Görsel Programlama",
            "Örgün Öğretim",
            True,
            "80",
            "90",
        )
        repo.add_student(s_pass)

        self.assertEqual(s_pass.average, 86.0)
        self.assertEqual(s_pass.letter_grade, "BA")
        self.assertEqual(s_pass.status, "Geçti")
        self.assertTrue(s_pass.is_passed)

        # Devamsız öğrenci notu yüksek olsa bile DZ ile kalmalıdır
        s_absent = validate_student_fields(
            "241501101",
            "Mert Ak",
            "Bilgisayar Mühendisliği",
            "Veri Yapıları",
            "İkinci Öğretim",
            False,
            "90",
            "95",
        )
        repo.add_student(s_absent)
        self.assertEqual(s_absent.letter_grade, "DZ")
        self.assertEqual(s_absent.status, "Kaldı (Devamsız)")
        self.assertFalse(s_absent.is_passed)

    def test_02_validation_rejects_invalid_inputs(self) -> None:
        # Boş öğrenci no
        with self.assertRaises(ValueError):
            validate_student_fields("", "Ali Veli", "Bilgisayar Mühendisliği", "Görsel Programlama", "Örgün Öğretim", True, "50", "60")

        # Sayısal olmayan not
        with self.assertRaises(ValueError):
            validate_student_fields("241501102", "Ali Veli", "Bilgisayar Mühendisliği", "Görsel Programlama", "Örgün Öğretim", True, "abc", "60")

        # Sınır dışı not (>100 veya <0)
        with self.assertRaises(ValueError):
            validate_student_fields("241501102", "Ali Veli", "Bilgisayar Mühendisliği", "Görsel Programlama", "Örgün Öğretim", True, "105", "60")
        with self.assertRaises(ValueError):
            validate_student_fields("241501102", "Ali Veli", "Bilgisayar Mühendisliği", "Görsel Programlama", "Örgün Öğretim", True, "50", "-5")

        # Ad soyadda rakam
        with self.assertRaises(ValueError):
            validate_student_fields("241501102", "Ali123 Veli", "Bilgisayar Mühendisliği", "Görsel Programlama", "Örgün Öğretim", True, "50", "60")

        # Mükerrer öğrenci numarası
        repo = StudentRepository(get_sample_students())
        dup = validate_student_fields("241501001", "Yeni İsim", "Bilgisayar Mühendisliği", "Görsel Programlama", "Örgün Öğretim", True, "70", "80")
        with self.assertRaises(ValueError):
            repo.add_student(dup)

    def test_03_update_and_delete_student(self) -> None:
        repo = StudentRepository(get_sample_students())
        initial_count = len(repo.get_all())

        updated = validate_student_fields(
            "241501004",
            "Can Öztürk",
            "Yazılım Mühendisliği",
            "Yazılım Mimarisi",
            "Örgün Öğretim",
            True,
            "75",
            "85",
        )
        repo.update_student("241501004", updated)
        fetched = repo.get_by_no("241501004")
        self.assertIsNotNone(fetched)
        self.assertEqual(fetched.average, 81.0)
        self.assertEqual(fetched.status, "Geçti")

        removed = repo.delete_student("241501004")
        self.assertEqual(removed.student_no, "241501004")
        self.assertEqual(len(repo.get_all()), initial_count - 1)
        self.assertIsNone(repo.get_by_no("241501004"))

    def test_04_filter_and_summary(self) -> None:
        repo = StudentRepository(get_sample_students())
        summary = repo.get_summary()
        self.assertEqual(summary["total"], 8)
        self.assertEqual(summary["passed"], 5)
        self.assertEqual(summary["failed"], 3)

        filtered = repo.filter_students(department="Bilgisayar Mühendisliği", status_filter="Geçti", search_text="Ayşe")
        self.assertEqual(len(filtered), 1)
        self.assertEqual(filtered[0].student_no, "241501001")

    def test_05_json_save_load_and_corrupt_file(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            json_path = Path(tmp) / "test_students.json"
            students = get_sample_students()
            save_students_json(json_path, students)

            loaded = load_students_json(json_path)
            self.assertEqual(len(loaded), len(students))
            self.assertEqual(loaded[0].full_name, students[0].full_name)

            # Bozuk JSON kontrolü
            bad_path = Path(tmp) / "bad.json"
            bad_path.write_text("{bozuk json", encoding="utf-8")
            with self.assertRaises(ValueError):
                load_students_json(bad_path)

    def test_06_csv_export_and_import(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            csv_path = Path(tmp) / "export.csv"
            students = get_sample_students()
            export_students_csv(csv_path, students)

            imported = import_students_csv(csv_path)
            self.assertEqual(len(imported), len(students))
            self.assertEqual(imported[2].student_no, students[2].student_no)
            self.assertEqual(imported[4].attendance_ok, False)


class TestMultiScreenGUI(unittest.TestCase):
    """Çoklu pencere, veri aktarımı ve olay akışını gerçek Tkinter üzerinde test eder."""

    def test_07_multi_screen_sync_and_data_transfer(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            data_path = Path(tmp) / "gui_students.json"
            save_students_json(data_path, get_sample_students())

            app = MainApplication(data_path=data_path)
            app.withdraw()
            try:
                app.update()
                self.assertEqual(app.var_total.get(), "8")

                # Liste ekranını aç
                list_win = app.open_student_list()
                list_win.update()
                self.assertEqual(len(list_win.tree.get_children()), 8)

                # Form ekranını yeni kayıt modunda aç ve öğrenci ekle
                form_win = app.open_student_form(None)
                form_win.update()
                form_win.var_no.set("241509999")
                form_win.var_name.set("Test Öğrenci")
                form_win.var_midterm.set("70")
                form_win.var_final.set("80")

                with patch("ui_form.messagebox.showinfo"):
                    form_win.save_student()
                app.update()

                # Ana ekran ve Liste ekranının otomatik güncellendiğini doğrula
                self.assertEqual(app.var_total.get(), "9")
                self.assertIn("241509999", list_win.tree.get_children())

                # Veri aktarımı: seçili öğrenciyi düzenleme formuna ve karne ekranına aktar
                edit_win = app.open_student_form("241509999")
                edit_win.update()
                self.assertEqual(edit_win.var_name.get(), "Test Öğrenci")

                detail_win = app.open_student_detail("241509999")
                detail_win.update()
                self.assertEqual(detail_win._fields["average"].get(), "76.00")
                self.assertEqual(detail_win._fields["status"].get(), "Geçti")
            finally:
                app.destroy()


if __name__ == "__main__":
    unittest.main(verbosity=2)
