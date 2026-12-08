# نسخهٔ بومی اندروید وزن‌یاب عروض

این نسخه با **Python + Kivy** نوشته شده است. در برنامهٔ اندروید هیچ HTML، JavaScript، FastAPI یا WebView وجود ندارد. رابط کاربری، انتخاب ارکان، بررسی وزن و تولید صدای چهارگاه/ضربه در خود برنامهٔ پایتون انجام می‌شود.

## امکانات فعلی
- دریافت بیت تصادفی و اطلاعات وزن از سرویس‌های عمومی گنجور (نیازمند اینترنت)
- نمایش ۱۵ رکن قابل انتخاب و امکان انتخاب تکراری/حذف با لمس دوباره
- بررسی پاسخ و نمایش درصد مطابقت
- پخش نغمهٔ پیوستهٔ چهارگاه و ضربهٔ هجایی با سه سرعت
- رابط کاربری بومی Kivy؛ بدون صفحهٔ وب

## ساخت APK

ساخت APK با Buildozer در Linux یا WSL2 (Ubuntu) انجام می‌شود. Android Studio لازم نیست، ولی Buildozer ابزارهای Android SDK/NDK و Gradle را در اولین ساخت دریافت می‌کند.

در Ubuntu/WSL2 ترمینال را در همین پوشه باز کن و دستورها را اجرا کن:

```bash
sudo apt update
sudo apt install -y python3 python3-pip python3-venv git zip unzip \
  openjdk-17-jdk build-essential autoconf automake libtool pkg-config \
  zlib1g-dev libncurses-dev libffi-dev libssl-dev cmake
python3 -m venv .venv
source .venv/bin/activate
pip install --upgrade pip setuptools wheel
pip install buildozer cython==0.29.36
buildozer android debug
```

اولین ساخت ممکن است طولانی باشد و چند گیگابایت دانلود کند. خروجی APK در پوشهٔ `bin/` قرار می‌گیرد.

برای نصب روی گوشی با USB debugging فعال:

```bash
buildozer android debug deploy run
```

یا فایل APK داخل `bin/` را به گوشی منتقل و نصب کن.

## نکات
- این برنامه برای دریافت بیت و وزن به اینترنت نیاز دارد؛ اما برای رابط، تحلیل ارکان و تولید صدا به سرور شخصی یا نصب پایتون روی گوشی نیاز ندارد.
- برای ساخت نسخهٔ نهایی انتشار (Release) باید APK امضا شود.
- این سورس در محیط فعلی فقط از نظر نحوی بررسی شده است؛ APK نهایی در این محیط ساخته یا روی دستگاه اندرویدی آزمایش نشده است.
