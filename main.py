"""Entry point aplikasi desktop PawCare."""
from hewan.gui import AplikasiPawCare  # Jendela utama dan login.

if __name__ == '__main__':
    aplikasi = AplikasiPawCare()
    if aplikasi.tk.call('info', 'commands', 'winfo'):
        aplikasi.mainloop()
