# REST API Case Study

Bu proje, Python backend geliştirme becerilerimi göstermek için hazırladığım bir case study çalışmasıdır. FastAPI framework'ü kullanarak modern bir REST API geliştirdim.

## Proje Hakkında

Projede kullanıcı yönetimi ve ürün (item) yönetimi için kapsamlı bir API oluşturdum. JWT tabanlı kimlik doğrulama, Redis ile önbellekleme ve PostgreSQL veritabanı kullandım. Tüm endpoint'ler için testler yazdım.

## Kullandığım Teknolojiler

- **FastAPI** - Modern ve hızlı Python web framework
- **PostgreSQL** - Veritabanı (SQLAlchemy async ile)
- **Redis** - Önbellekleme için
- **JWT** - Kimlik doğrulama (python-jose + bcrypt)
- **Pydantic** - Veri validasyonu
- **pytest** - Test framework
- **Docker** - Konteynerizasyon

## Kurulum

### Docker ile (Önerilen)

```bash
git clone https://github.com/alperenyilmaz99/rest-api-case.git
cd rest-api-case

cp env.example .env
docker-compose up -d
```

API http://localhost:8000 adresinde çalışacak. Swagger dokümantasyonu için http://localhost:8000/docs adresini ziyaret edebilirsiniz.

### Manuel Kurulum

```bash
python -m venv venv
.\venv\Scripts\activate  # Windows

pip install -r requirements.txt
cp env.example .env

uvicorn app.main:app --reload
```

## API Endpoint'leri

### Kullanıcı İşlemleri

| Endpoint | Metod | Açıklama |
|----------|-------|----------|
| `/api/users/register` | POST | Yeni kullanıcı kaydı |
| `/api/users/login` | POST | Giriş yap, token al |
| `/api/users/refresh` | POST | Token yenile |
| `/api/users/profile` | GET | Profil bilgilerini getir |
| `/api/users/profile` | PUT | Profil güncelle |
| `/api/users/logout` | POST | Çıkış yap |

### Ürün İşlemleri

| Endpoint | Metod | Açıklama |
|----------|-------|----------|
| `/api/items` | GET | Ürünleri listele (sayfalama, filtreleme destekli) |
| `/api/items` | POST | Yeni ürün ekle |
| `/api/items/{id}` | GET | Ürün detayı |
| `/api/items/{id}` | PUT | Ürün güncelle |
| `/api/items/{id}` | DELETE | Ürün sil (soft delete) |
| `/api/items/analytics/category-density` | GET | Kategori bazlı analiz |

## Örnek Kullanım

### Kayıt Ol

```bash
curl -X POST http://localhost:8000/api/users/register \
  -H "Content-Type: application/json" \
  -d '{
    "email": "alperen@example.com",
    "password": "Sifre123!",
    "first_name": "Alperen",
    "last_name": "Yılmaz"
  }'
```

### Giriş Yap

```bash
curl -X POST http://localhost:8000/api/users/login \
  -H "Content-Type: application/json" \
  -d '{
    "email": "alperen@example.com",
    "password": "Sifre123!"
  }'
```

Dönen `access_token`'ı diğer isteklerde `Authorization: Bearer <token>` şeklinde kullanabilirsiniz.

### Ürün Listele (Filtreli)

```bash
curl "http://localhost:8000/api/items?category=electronics&status=active&sort_by=price&sort_order=desc"
```

## Testler

```bash
# Tüm testleri çalıştır
pytest

# Coverage raporu ile
pytest --cov=app --cov-report=term-missing
```

## Proje Yapısı

```
├── app/
│   ├── main.py           # Uygulama başlangıç noktası
│   ├── config.py         # Ayarlar
│   ├── database.py       # Veritabanı bağlantısı
│   ├── models/           # SQLAlchemy modelleri
│   ├── schemas/          # Pydantic şemaları
│   ├── routers/          # API endpoint'leri
│   ├── services/         # İş mantığı
│   ├── middleware/       # Auth middleware
│   └── utils/            # Yardımcı fonksiyonlar
├── tests/                # Test dosyaları
├── Dockerfile
├── docker-compose.yml
└── requirements.txt
```

## Öne Çıkan Özellikler

- JWT ile access/refresh token mekanizması
- Şifre kontrolü (büyük harf, küçük harf, rakam, özel karakter zorunlu)
- Merkezi hata yönetimi ve tutarlı response formatı
- Redis ile cache (analytics endpoint'i için)
- Soft delete 
- Async/await ile performans optimizasyonu
- Connection pooling
- Kapsamlı test coverage

## Environment Variables

`.env` dosyasında ayarlanması gereken değişkenler:

```env
DATABASE_URL=postgresql+asyncpg://postgres:postgres@localhost:5432/backend_db
REDIS_URL=redis://localhost:6379/0
JWT_SECRET_KEY=gizli-anahtar-buraya
ACCESS_TOKEN_EXPIRE_MINUTES=60
REFRESH_TOKEN_EXPIRE_DAYS=7
```

---

Alperen Yılmaz
