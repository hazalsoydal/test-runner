# ⚡ QA Runner — Gerçek pytest Execution Tracker

Testleri **gerçekten çalıştıran**, sonuçları SQLite'a kaydeden ve Streamlit UI'da gösteren bir QA takip sistemi.

---

## 📁 Proje Yapısı

```
qa_runner/
├── app.py                          # Streamlit UI (ana uygulama)
├── runner.py                       # Gerçek pytest motoru
├── database.py                     # SQLite katmanı
├── requirements.txt
├── qa_runner.db                    # Otomatik oluşur
├── uploads/                        # Yüklenen test dosyaları buraya gelir
├── reports/                        # pytest JSON raporları buraya gelir
└── example_tests/
    ├── example_selenium_tests.py   # 6 Selenium testi (5 PASS, 1 FAIL)
    └── example_appium_tests.py     # 6 Appium testi (5 PASS, 1 FAIL)
```

---

## 🚀 Kurulum & Çalıştırma

```bash
# 1. Bağımlılıkları kur
pip install -r requirements.txt

# 2. UI'ı başlat
streamlit run app.py
```

Tarayıcında **http://localhost:8501** açılır.

---

## 🔄 Nasıl Kullanılır

1. Sol panelden `.py` uzantılı bir pytest dosyası yükle
2. **▶ Run pytest** butonuna bas
3. Sistem `pytest` komutunu gerçekten çalıştırır
4. Sonuçlar: test adı, status, süre, log — SQLite'a kaydedilir
5. **Last Run** sekmesinde detayları gör
6. **History** sekmesinde tüm geçmişi filtrele

---

## 🧪 Kendi Test Dosyanı Yazma

```python
# my_login_test.py
from selenium import webdriver  # pip install selenium
from selenium.webdriver.common.by import By

def test_login_page_loads():
    driver = webdriver.Chrome()
    driver.get("https://example.com/login")
    assert "Login" in driver.title
    driver.quit()

def test_api_health_check():
    import requests
    r = requests.get("https://httpbin.org/get")
    assert r.status_code == 200
    assert "url" in r.json()
```

Bu dosyayı sisteme yükle → Run → Sonuçlar otomatik kaydedilir.

---

## 🗄️ SQL Kavramları (Staj'da Öğrendiğin)

| Sorgu | Nerede Kullanıldı |
|---|---|
| `CREATE TABLE IF NOT EXISTS` | `init_db()` — schema kurulumu |
| `INSERT INTO` | `insert_session()`, `insert_test_run()` — her test kaydı |
| `SELECT * WHERE tool = ?` | `fetch_runs()` — araç filtresi |
| `GROUP BY status` | `fetch_stats()` — pass/fail sayımı |
| `ORDER BY id DESC` | Her sorguda — en yeni önce |
| Foreign key (`session_id`) | `test_runs → run_sessions` ilişkisi |

---

## ⚙️ runner.py Nasıl Çalışıyor?

```python
subprocess.run([
    "python", "-m", "pytest",
    "test_dosyan.py",
    "--json-report",
    "--json-report-file=rapor.json",
    "-v",
    "--tb=short",
])
```

`pytest-json-report` eklentisi her testin adını, durumunu, süresini ve traceback'ini JSON'a yazar. `runner.py` bunu okur, tool'u tespit eder (Selenium/Appium/Playwright) ve SQLite'a kaydeder.
