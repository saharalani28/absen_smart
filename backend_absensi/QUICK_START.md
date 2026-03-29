# 🚀 QUICK START GUIDE - BACKEND

Panduan cepat untuk menjalankan backend API.

---

## ⚡ 3 LANGKAH CEPAT

### 1️⃣ Install Dependencies
```bash
cd backend_absensi
pip install -r requirements.txt
```

### 2️⃣ Jalankan Server
```bash
python app.py
```

### 3️⃣ Test API
Buka browser: http://localhost:5000

---

## 🧪 Testing Manual

### 1. Test Health Check
```bash
curl http://localhost:5000/health
```

**Expected:**
```json
{
  "status": "healthy",
  "database": "connected"
}
```

### 2. Login Dosen
```bash
curl -X POST http://localhost:5000/api/auth/login \
  -H "Content-Type: application/json" \
  -d '{"username":"dosen","password":"dosen123"}'
```

**Copy token dari response!**

### 3. Get Dashboard Stats
```bash
curl http://localhost:5000/api/attendance/dashboard-stats \
  -H "Authorization: Bearer PASTE_TOKEN_HERE"
```

---

## 🔗 Connect dengan Frontend React

### Update Frontend API URL

Di frontend React Anda, pastikan API base URL mengarah ke:
```javascript
const API_BASE_URL = 'http://localhost:5000/api';
```

### Contoh Fetch dari Frontend

**Login:**
```javascript
const response = await fetch('http://localhost:5000/api/auth/login', {
  method: 'POST',
  headers: {
    'Content-Type': 'application/json'
  },
  body: JSON.stringify({
    username: 'dosen',
    password: 'dosen123'
  })
});

const data = await response.json();
console.log(data.token); // Save this token!
```

**Face Verification:**
```javascript
// Ambil gambar dari webcam sebagai base64
const imageBase64 = canvas.toDataURL('image/jpeg');

const response = await fetch('http://localhost:5000/api/face/verify', {
  method: 'POST',
  headers: {
    'Content-Type': 'application/json',
    'Authorization': `Bearer ${token}`
  },
  body: JSON.stringify({
    image: imageBase64
  })
});

const data = await response.json();
if (data.verified) {
  console.log('Absensi berhasil!', data.student);
}
```

---

## 📋 Checklist Setup

- [ ] Python 3.8+ terinstall
- [ ] Dependencies terinstall (`pip install -r requirements.txt`)
- [ ] Server berjalan di port 5000
- [ ] Database `database.db` terbuat
- [ ] Bisa login dengan username `dosen` password `dosen123`
- [ ] Folder `haarcascades/` berisi file XML
- [ ] Frontend React bisa connect ke `http://localhost:5000`

---

## 🐛 Common Issues

### Port 5000 sudah dipakai
Ganti port di `app.py`:
```python
app.run(port=5001)  # Ganti ke 5001
```

### CORS Error
Tambahkan origin frontend ke `config.py`:
```python
CORS_ORIGINS = [
    "http://localhost:5173",
    "http://localhost:3000"
]
```

### Module not found
```bash
pip install -r requirements.txt --break-system-packages
```

---

## 📞 Need Help?

Baca **README.md** untuk dokumentasi lengkap!

---

**Semangat! 🔥**
