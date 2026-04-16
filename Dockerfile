# Gunakan image Python resmi sebagai dasar
FROM python:3.11-slim

# Tentukan direktori kerja di dalam kontainer
WORKDIR /app

# Salin file requirements dulu agar Docker bisa cache layer ini
COPY requirements.txt .

# Install dependencies
RUN pip install --no-cache-dir -r requirements.txt

# Salin seluruh kode aplikasi ke dalam kontainer
COPY . .

# Beritahu Docker port mana yang akan digunakan
EXPOSE 5000

# Jalankan aplikasi
CMD ["python", "app.py"]