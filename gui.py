from __future__ import annotations

from pathlib import Path
from tkinter import filedialog, messagebox
import customtkinter as ctk

from cleaner.reporter import format_size
from cleaner.scanner import MatchedFile, delete_files, find_matching_files

ctk.set_appearance_mode("dark")
ctk.set_default_color_theme("blue")


class FileCleanerApp(ctk.CTk):
    def __init__(self) -> None:
        super().__init__()
        self.title("File & Log Cleaner")
        self.geometry("820x560")
        self.minsize(720, 480)

        self.matched_files: list[MatchedFile] = []

        self._build_ui()

    def _build_ui(self) -> None:
        self.grid_columnconfigure(0, weight=1)
        self.grid_rowconfigure(2, weight=1)

        # --- Üst Panel: Klasör Seçimi ---
        folder_frame = ctk.CTkFrame(self)
        folder_frame.grid(row=0, column=0, padx=16, pady=(16, 8), sticky="ew")
        folder_frame.grid_columnconfigure(1, weight=1)

        ctk.CTkLabel(folder_frame, text="Hedef Klasör:").grid(
            row=0, column=0, padx=(12, 8), pady=12
        )

        self.dir_entry = ctk.CTkEntry(
            folder_frame, placeholder_text="Taranacak klasörü seçin veya yolunu girin..."
        )
        self.dir_entry.grid(row=0, column=1, padx=8, pady=12, sticky="ew")

        ctk.CTkButton(
            folder_frame, text="Klasör Seç", width=110, command=self._select_folder
        ).grid(row=0, column=2, padx=(8, 12), pady=12)

        # --- Orta Panel: Filtreler ve Aksiyon Butonları ---
        filter_frame = ctk.CTkFrame(self)
        filter_frame.grid(row=1, column=0, padx=16, pady=8, sticky="ew")
        filter_frame.grid_columnconfigure(1, weight=1)

        ctk.CTkLabel(filter_frame, text="Uzantılar:").grid(
            row=0, column=0, padx=(12, 8), pady=(12, 6), sticky="w"
        )
        self.ext_entry = ctk.CTkEntry(
            filter_frame, placeholder_text="Örn: .log .tmp (boş bırakılırsa tümü)"
        )
        self.ext_entry.grid(row=0, column=1, padx=8, pady=(12, 6), sticky="ew")

        ctk.CTkLabel(filter_frame, text="Min. Yaş (Gün):").grid(
            row=0, column=2, padx=(12, 8), pady=(12, 6), sticky="w"
        )
        self.age_entry = ctk.CTkEntry(filter_frame, width=80, placeholder_text="0")
        self.age_entry.grid(row=0, column=3, padx=(0, 12), pady=(12, 6), sticky="w")

        # Seçenek Kutuları (Checkbox)
        options_row = ctk.CTkFrame(filter_frame, fg_color="transparent")
        options_row.grid(row=1, column=0, columnspan=4, padx=12, pady=(4, 12), sticky="ew")

        self.empty_var = ctk.BooleanVar(value=False)
        self.recursive_var = ctk.BooleanVar(value=True)

        ctk.CTkCheckBox(
            options_row, text="Yalnızca 0 byte (boş) dosyalar", variable=self.empty_var
        ).pack(side="left", padx=(0, 18))

        ctk.CTkCheckBox(
            options_row, text="Alt klasörleri dahil et", variable=self.recursive_var
        ).pack(side="left")

        # Butonlar (Sağ Taraf)
        self.delete_btn = ctk.CTkButton(
            options_row,
            text="Bulunanları Sil",
            fg_color="#b91c1c",
            hover_color="#991b1b",
            state="disabled",
            command=self._delete_matched,
        )
        self.delete_btn.pack(side="right", padx=(8, 0))

        self.scan_btn = ctk.CTkButton(
            options_row,
            text="Tara (Önizleme)",
            command=self._scan_files,
        )
        self.scan_btn.pack(side="right")

        # --- Sonuç Listesi Alanı ---
        result_frame = ctk.CTkFrame(self)
        result_frame.grid(row=2, column=0, padx=16, pady=8, sticky="nsew")
        result_frame.grid_columnconfigure(0, weight=1)
        result_frame.grid_rowconfigure(0, weight=1)

        self.result_box = ctk.CTkTextbox(result_frame, font=("Consolas", 12))
        self.result_box.grid(row=0, column=0, padx=12, pady=12, sticky="nsew")
        self.result_box.insert(
            "1.0",
            "Hazır. Bir klasör seçip 'Tara (Önizleme)' butonuna basın.\n"
            "Not: Önizleme aşamasında hiçbir dosya silinmez.\n",
        )
        self.result_box.configure(state="disabled")

        # --- Alt Durum Çubuğu ---
        self.status_label = ctk.CTkLabel(
            self, text="Durum: Bekleniyor", anchor="w"
        )
        self.status_label.grid(row=3, column=0, padx=20, pady=(4, 12), sticky="ew")

    def _select_folder(self) -> None:
        selected = filedialog.askdirectory(title="Taranacak Klasörü Seçin")
        if selected:
            self.dir_entry.delete(0, "end")
            self.dir_entry.insert(0, selected)

    def _parse_extensions(self) -> list[str] | None:
        raw = self.ext_entry.get().strip()
        if not raw:
            return None
        # Hem boşluk hem virgül ile ayırmayı destekle
        parts = raw.replace(",", " ").split()
        return [p for p in parts if p]

    def _parse_min_age(self) -> int | None:
        raw = self.age_entry.get().strip()
        if not raw:
            return None
        return int(raw)

    def _write_output(self, text: str) -> None:
        self.result_box.configure(state="normal")
        self.result_box.delete("1.0", "end")
        self.result_box.insert("1.0", text)
        self.result_box.configure(state="disabled")

    def _scan_files(self) -> None:
        raw_dir = self.dir_entry.get().strip()
        if not raw_dir:
            messagebox.showwarning("Eksik Bilgi", "Lütfen önce taranacak klasörü seçin.")
            return

        try:
            min_age = self._parse_min_age()
        except ValueError:
            messagebox.showerror("Geçersiz Değer", "Minimum yaş alanı tam sayı olmalıdır.")
            return

        try:
            self.matched_files = find_matching_files(
                target_dir=Path(raw_dir),
                extensions=self._parse_extensions(),
                min_age_days=min_age,
                only_empty=self.empty_var.get(),
                recursive=self.recursive_var.get(),
            )
        except (FileNotFoundError, ValueError) as exc:
            messagebox.showerror("Tarama Hatası", str(exc))
            return

        if not self.matched_files:
            self._write_output("Kriterlere uyan dosya bulunamadı.\n")
            self.delete_btn.configure(state="disabled")
            self.status_label.configure(text="Durum: 0 dosya bulundu")
            return

        total_bytes = sum(f.size_bytes for f in self.matched_files)
        lines = [
            f"=== DRY-RUN (Önizleme) | Eşleşen: {len(self.matched_files)} dosya | "
            f"Toplam: {format_size(total_bytes)} ===\n"
        ]
        for idx, item in enumerate(self.matched_files, start=1):
            lines.append(f"{idx:>3}. {item.path} ({format_size(item.size_bytes)})")

        self._write_output("\n".join(lines))
        self.delete_btn.configure(state="normal")
        self.status_label.configure(
            text=f"Durum: {len(self.matched_files)} dosya bulundu ({format_size(total_bytes)}) — Silmeye hazır"
        )

    def _delete_matched(self) -> None:
        if not self.matched_files:
            return

        count = len(self.matched_files)
        confirmed = messagebox.askyesno(
            "Kalıcı Silme Onayı",
            f"{count} dosya Geri Dönüşüm Kutusu'na gönderilmeden kalıcı olarak silinecek.\n\n"
            "Devam etmek istiyor musunuz?",
        )
        if not confirmed:
            return

        results = delete_files(self.matched_files, dry_run=False)
        deleted_count = sum(1 for f in results if f.deleted)
        error_count = sum(1 for f in results if f.error)

        lines = [f"=== SİLME SONUCU | Silinen: {deleted_count} | Hata: {error_count} ===\n"]
        for idx, item in enumerate(results, start=1):
            if item.deleted:
                status = "SİLİNDİ"
            elif item.error:
                status = f"HATA: {item.error}"
            else:
                status = "ATLANDI"
            lines.append(f"{idx:>3}. [{status}] {item.path}")

        self._write_output("\n".join(lines))
        self.matched_files = []
        self.delete_btn.configure(state="disabled")
        self.status_label.configure(
            text=f"Durum: İşlem tamamlandı ({deleted_count} silindi, {error_count} hata)"
        )


def main() -> None:
    app = FileCleanerApp()
    app.mainloop()


if __name__ == "__main__":
    main()