# Soal 5 - Sistem Antrian dan Pembayaran Klinik
# Teknik Pemrograman - Sistem Informasi Semester 1

polis = [
    ["UMM", "Poli Umum", "dr. Hendra", 50000, 5, 0],
    ["GGI", "Poli Gigi", "drg. Sari", 75000, 3, 0],
    ["ANK", "Poli Anak", "dr. Maya", 60000, 4, 0]
]

treatments = [
    ["T01", "Suntik", 35000, "ALL"],
    ["T02", "Nebulizer", 80000, "ALL"],
    ["T03", "Cabut gigi", 150000, "GGI"],
    ["T04", "Tambal gigi", 120000, "GGI"]
]

queue = []

def show_menu():
    print("\n===== KLINIK KAMPUS =====")
    print("1. Daftar antrian")
    print("2. Panggil pasien berikutnya")
    print("3. Selesaikan pemeriksaan dan bayar")
    print("4. Lihat antrian")
    print("5. Batalkan antrian")
    print("6. Rekap harian")
    print("0. Tutup klinik")

def get_number(prompt, minimum, maximum):
    while True:
        try:
            value = int(input(prompt))
            if minimum <= value <= maximum:
                return value
            print(f"Masukkan angka {minimum}-{maximum}.")
        except ValueError:
            print("Input harus berupa angka.")

def get_yes_no(prompt):
    while True:
        value = input(prompt).strip().lower()
        if value in ["y", "n"]:
            return value
        print("Masukkan y atau n.")

def find_poli(code):
    for poli in polis:
        if poli[0] == code:
            return poli
    return None

def choose_poli():
    print("\nDaftar poli:")
    for i, poli in enumerate(polis, 1):
        print(f"{i}. {poli[0]} - {poli[1]}")
    choice = get_number("Pilih poli: ", 1, len(polis))
    return polis[choice - 1]

def count_registrants(poli_code):
    return sum(1 for patient in queue if patient[3] == poli_code)

def is_priority(patient):
    return patient[2] >= 60 or patient[4]

def get_next_number(poli):
    poli[5] += 1
    return f"{poli[0]}-{poli[5]:03d}"

def register_patient():
    while True:
        name = input("Nama pasien: ").strip()
        if name:
            break
        print("Nama tidak boleh kosong.")

    age = get_number("Umur (0-120): ", 0, 120)
    poli = choose_poli()

    if poli[0] == "ANK" and age > 12:
        print("Pendaftaran ditolak: Poli Anak maksimal 12 tahun.")
        return

    if count_registrants(poli[0]) >= poli[4]:
        print("Pendaftaran ditolak: kuota poli sudah penuh.")
        return

    pregnant = False
    if 15 <= age <= 50:
        pregnant = get_yes_no("Hamil? (y/n): ") == "y"

    bpjs = get_yes_no("Peserta BPJS? (y/n): ") == "y"
    ticket = get_next_number(poli)

    patient = [
        ticket, name, age, poli[0], pregnant or age >= 60,
        bpjs, "Menunggu", 0
    ]
    queue.append(patient)
    print(f"Berhasil daftar. Nomor antrian: {ticket}")

def call_patient():
    poli = choose_poli()

    for patient in queue:
        if patient[3] == poli[0] and patient[6] == "Diperiksa":
            print("Masih ada pasien yang sedang diperiksa di poli ini.")
            return

    waiting = [
        p for p in queue
        if p[3] == poli[0] and p[6] == "Menunggu"
    ]

    if not waiting:
        print("Tidak ada pasien menunggu.")
        return

    priority = [p for p in waiting if is_priority(p)]
    if priority:
        selected = priority[0]
    else:
        selected = waiting[0]

    selected[6] = "Diperiksa"
    print(f"Pasien dipanggil: {selected[0]} - {selected[1]}")

def show_treatments(poli_code):
    available = []
    for treatment in treatments:
        if treatment[3] == "ALL" or treatment[3] == poli_code:
            available.append(treatment)

    for i, treatment in enumerate(available, 1):
        print(f"{i}. {treatment[0]} - {treatment[1]} Rp{treatment[2]:,}")
    return available

def calculate_bill(patient, poli, selected_treatments):
    total = poli[3] + sum(t[2] for t in selected_treatments)

    if patient[5]:
        consultation = 0
        treatment_total = sum(t[2] for t in selected_treatments)
        total = consultation + treatment_total * 0.5
    elif patient[2] >= 60:
        total *= 0.9

    return int(total)

def print_receipt(patient, poli, selected_treatments, total):
    print("\n===== STRUK PEMBAYARAN =====")
    print(f"No. Antrian : {patient[0]}")
    print(f"Nama        : {patient[1]}")
    print(f"Poli        : {poli[1]}")
    print(f"Konsultasi  : Rp{poli[3]:,}")

    if selected_treatments:
        print("Tindakan:")
        for treatment in selected_treatments:
            print(f"- {treatment[1]} Rp{treatment[2]:,}")

    if patient[5]:
        print("BPJS: konsultasi gratis, tindakan 50%")
    elif patient[2] >= 60:
        print("Diskon lansia: 10%")

    print(f"TOTAL: Rp{total:,}")

def finish_examination():
    poli = choose_poli()
    current = None

    for patient in queue:
        if patient[3] == poli[0] and patient[6] == "Diperiksa":
            current = patient
            break

    if current is None:
        print("Tidak ada pasien yang sedang diperiksa.")
        return

    available = show_treatments(poli[0])
    selected = []

    while True:
        choice = get_number("Pilih tindakan (0 selesai): ", 0, len(available))
        if choice == 0:
            break

        treatment = available[choice - 1]
        selected.append(treatment)
        print(f"{treatment[1]} ditambahkan.")

    total = calculate_bill(current, poli, selected)
    current[7] = total
    current[6] = "Selesai"
    print_receipt(current, poli, selected, total)

def cancel_queue():
    ticket = input("Masukkan nomor antrian yang dibatalkan: ").strip().upper()

    for patient in queue:
        if patient[0] == ticket:
            if patient[6] != "Menunggu":
                print("Hanya antrian dengan status Menunggu yang bisa dibatalkan.")
                return
            patient[6] = "Batal"
            print("Antrian berhasil dibatalkan.")
            return

    print("Nomor antrian tidak ditemukan.")

def show_queue():
    if not queue:
        print("Belum ada pasien.")
        return

    for poli in polis:
        print(f"\n--- {poli[1]} ---")
        found = False
        for patient in queue:
            if patient[3] == poli[0]:
                marker = " (P)" if is_priority(patient) else ""
                print(f"{patient[0]} {patient[1]} {patient[2]} {patient[6]}{marker}")
                found = True
        if not found:
            print("Belum ada pasien.")

def daily_report():
    if not queue:
        print("Data klinik masih kosong.")
        return

    print("\n===== REKAP HARIAN =====")
    max_count = -1
    most_poli = None

    for poli in polis:
        count = count_registrants(poli[0])
        remaining = poli[4] - count
        print(f"{poli[1]}: {count} pendaftar | sisa {remaining}")

        if count > max_count:
            max_count = count
            most_poli = poli

    completed = sum(1 for p in queue if p[6] == "Selesai")
    cancelled = sum(1 for p in queue if p[6] == "Batal")
    waiting = sum(1 for p in queue if p[6] == "Menunggu")
    revenue = sum(p[7] for p in queue if p[6] == "Selesai")
    bpjs_count = sum(1 for p in queue if p[5])

    print(f"Selesai  : {completed}")
    print(f"Batal    : {cancelled}")
    print(f"Menunggu : {waiting}")
    print(f"Pendapatan: Rp{revenue:,}")
    print(f"Pasien BPJS: {bpjs_count}")
    print(f"Poli terbanyak: {most_poli[1]} ({max_count})")

def main():
    while True:
        show_menu()
        choice = get_number("Pilih menu: ", 0, 6)

        if choice == 1:
            register_patient()
        elif choice == 2:
            call_patient()
        elif choice == 3:
            finish_examination()
        elif choice == 4:
            show_queue()
        elif choice == 5:
            cancel_queue()
        elif choice == 6:
            daily_report()
        else:
            print("Klinik ditutup.")
            break

if __name__ == "__main__":
    main()
