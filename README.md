# Ovoz yig'ish boti

Oddiy Telegram bot: foydalanuvchi ma'lumotlarini yig'adi, loyiha havolasini beradi,
skrinshotni avtomatik qabul qiladi va adminga yuboradi.

## Fayllar

- `bot.py` — botning asosiy kodi
- `database.py` — SQLite baza bilan ishlash
- `export_excel.py` — ro'yxatni Excel faylga aylantirish
- `requirements.txt` — kerakli kutubxonalar
- `.env.example` — sozlamalar namunasi

## O'z kompyuteringizda ishga tushirish (sinov uchun)

1. Python o'rnatilgan bo'lishi kerak (3.10 yoki undan yuqori)
2. Terminalda shu papkaga kiring va kutubxonalarni o'rnating:
   ```
   pip install -r requirements.txt
   ```
3. `.env.example` faylini nusxalab, nomini `.env` ga o'zgartiring
4. `.env` faylini oching va quyidagilarni to'ldiring:
   - `BOT_TOKEN` — @BotFather'dan olingan token
   - `ADMIN_ID` — @userinfobot orqali olingan shaxsiy ID raqamingiz
   - `PROJECT_LINK` — loyihangizning haqiqiy openbudget.uz havolasi
5. Botni ishga tushiring:
   ```
   python bot.py
   ```
6. Telegram'da botingizni topib, /start bosing

## Doimiy ishlashi uchun (server)

Render Free uchun repozitoriydagi `render.yaml` faylidan Blueprint yarating.
Neon'da Free PostgreSQL bazasini oching va uning ulanish manzilini
Render'dagi `DATABASE_URL` o'zgaruvchisiga kiriting. `BOT_TOKEN`, `ADMIN_ID`
va `PROJECT_LINK`ni Render'da sozlang. `WEBHOOK_SECRET` uchun, masalan,
`python -c "import secrets; print(secrets.token_urlsafe(32))"` orqali qiymat yarating.
GitHub'da avval ochiq turgan haqiqiy token yoki kalit bo'lsa, uni almashtiring.

Render `python webhook.py`ni ishga tushiradi. Bot PostgreSQL jadvallarini
yaratadi va Telegram webhook'ini Render manziliga ulaydi. Bir token bilan
faqat bitta bot nusxasini ishga tushiring. Render Free uyqudan uyg'onganda
birinchi javob kechikishi mumkin. Oldingi `votes.db` faylidagi yozuvlar
Neon'ga avtomatik ko'chmaydi.

## Buyruqlar

- `/start` — botni boshlash (har bir foydalanuvchi uchun)
- `/royxat` — qisqacha hisobot (faqat admin uchun)
- `/export` — to'liq ro'yxatni Excel faylida olish (faqat admin uchun)
