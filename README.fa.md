<div dir="rtl" align="right">

<div align="center">

<!-- WATCHTOWER_2026_LOGO -->
<picture>
  <source media="(prefers-color-scheme: dark)" srcset="./assets/modcraft-logo-dark.svg" />
  <source media="(prefers-color-scheme: light)" srcset="./assets/modcraft-logo-light.svg" />
  <img alt="ModCraft v2.0 — 2026 Semantic Architectural Logotype" src="./assets/modcraft-logo-dark.svg" width="540" />
</picture>
<br />


<img src="./assets/modcraft-hero-banner.png" width="100%" alt="مودکرفت نسخه ۲.۰ — پلتفرم جامع مهندسی، ساخت دقیق و پورت مودهای ماینکرفت برای تمام نسخه‌ها" />

<br />

<p>
  <a href="README.md"><img src="https://img.shields.io/badge/LANG-ENGLISH-00FFCC?style=for-the-badge&labelColor=161B22" alt="English Documentation" /></a>
  <a href="README.fa.md"><img src="https://img.shields.io/badge/مستندات_فارسی-PERSIAN_DOCS-FFB84D?style=for-the-badge&labelColor=161B22" alt="مستندات فارسی ModCraft" /></a>
  <a href="assets/video/modcraft-intro.mp4"><img src="https://img.shields.io/badge/ویدیو_معرفی-FULL_HD_MP4-38BDF8?style=for-the-badge&labelColor=161B22" alt="تماشای ویدیوی معرفی Full HD" /></a>
</p>

<p>
  <img src="assets/diagrams/modcraft-version-matrix.svg" width="100%" alt="ماتریس دوره‌های API ماینکرفت در مودکرفت" />
</p>

<a href="assets/video/modcraft-intro.mp4" title="برای تماشای ویدیوی کامل 1280×720 با صدا کلیک کنید">
  <img src="assets/video/modcraft-preview.webp" width="100%" alt="پیش‌نمایش متحرک ویدیوی معرفی ModCraft v2.0" />
</a>

<p>
  <sub>▲ <strong>پیش‌نمایش زنده</strong> — <a href="assets/video/modcraft-intro.mp4"><strong>تماشا / دانلود ویدیوی کامل Full HD (با صدا) ↗</strong></a> &nbsp;·&nbsp; <a href="README.md"><strong>English Documentation ↗</strong></a></sub>
</p>

</div>

---

## معرفی جامع ModCraft v2.0

**مودکرفت نسخه ۲.۰ (ModCraft v2.0)** یک پلتفرم تمام‌عیار و مهندسی‌شده برای **طراحی، تولید دقیق، پورت بین‌نسخه‌ای، آنالیز تداخل JAR/Mixin و مدیریت هوشمند مودهای ماینکرفت** روی **تمام نسخه‌های ماینکرفت (`1.12.2` تا `1.21.5+` و نسخه‌های آینده)** و هر چهار لودر اصلی (**Fabric**، **NeoForge**، **Forge** و **Quilt**) است.

در اکوسیستم ماینکرفت، تغییرات ساختاری بین نسخه‌ها باعث شکستن مداوم مودها می‌شود؛ از مهاجرت `Java 8` به `Java 17` و `Java 21` گرفته تا جایگزینی `NBT CompoundTag` با `DataComponentTypes` در نسخه `1.20.5+`، مفرد شدن پوشه‌های دیتاپک (`recipes/` به `recipe/` و `loot_tables/` به `loot_table/`) در `1.21+`، اجباری شدن `RegistryKey` در `1.21.2+`، فایل‌های تعریف مدل آیتم کلاینت `assets/<id>/items/*.json` در `1.21.4+` و جدایی `META-INF/neoforge.mods.toml`.

**مودکرفت تمام این قوانین و Eraهای API موجنگ را به‌صورت دترمینیستیک درون موتور کامپایلر و استودیوی Next.js خود پیاده‌سازی کرده است** تا بتوانید هر مودی که می‌خواهید را برای هر نسخه ماینکرفت با دقت مهندسی بالا تولید، پورت و بررسی کنید.

---

## معماری فنی سیستم

<div align="center">
  <img src="assets/diagrams/modcraft-architecture.svg" width="100%" alt="معماری فنی ModCraft v2.0" />
</div>

### قابلیت‌های کلیدی

1. **موتور جامع نسخه‌ها و Eraهای API (`modcraft/core/versions.py`)**:
   - پوشش کامل نسخه‌های `1.12.2` تا `1.21.5` به همراه **رزولور هوشمند نسخه‌های آینده** (مانند `1.21.6` و `1.22.0`).
   - تنظیم خودکار نسخه `JDK`، نسخه `Gradle`، عدد `pack_format` (منابع و داده)، مپینگ‌ها و فلگ‌های دقیق API.
2. **سازنده دقیق پروژه مود از Blueprint (`modcraft/core/scaffolder.py`)**:
   - تعریف مود با فایل JSON/YAML (آیتم‌ها، بلوک‌ها، دستورهای ساخت، کامندهای Brigadier، Mixinها و ترجمه دوزبانه `en_us` و `fa_ir`).
   - تولید خودکار کد Java منطبق با نسخه هدف، فایل‌های `build.gradle`، توصیف‌گر لودر (`fabric.mod.json` / `neoforge.mods.toml` / `mods.toml` / `quilt.mod.json` / `mcmod.info`) و **تکسچرهای پیکسل‌آرت ۱۶×۱۶ PNG** برای جلوگیری از بافت‌های گمشده درون بازی.
3. **پورت هوشمند بین نسخه‌ها و لودرها (`modcraft port`)**:
   - تحلیل دقیق تمام تغییرات شکسته‌شونده (Breaking Changes) هنگام انتقال مود از یک نسخه/لودر به نسخه/لودر دیگر (مثلاً `1.20.1 Forge ← 1.21.4 NeoForge`).
4. **آنالیز عمیق JAR، حل‌کننده SemVer/Maven و تشخیص برخورد Mixin (`modcraft scan`)**:
   - بررسی واقعی بازه‌های SemVer و بازه‌های Maven (مانند `[1.20.1,1.21)` و `~1.21.1`)، تشخیص وابستگی‌های گمشده، تداخل‌های اعلام‌شده (`breaks`/`conflicts`) و برخورد کلاس‌های Mixin.
5. **رزولور گراف وابستگی Modrinth با تأیید SHA-512 (`modcraft resolve`)**:
   - دریافت خودکار نسخه سازگار مودها و وابستگی‌های زیرمجموعه و تولید فایل قفل `modpack.lock.json`.
6. **استودیوی وب Next.js 15 با طراحی Obsidian + دستیار BM25 RAG**:
   - رابط کاربری تعاملی دوزبانه (فارسی/انگلیسی) با پیش‌نمایش زنده کد Java/TOML/JSON همزمان با تغییر نسخه ماینکرفت.

---

## مقایسه درون بازی — قبل و بعد از ساخت مود با مودکرفت

<div align="center">
  <img src="assets/modcraft-before-after.png" width="100%" alt="مقایسه ماینکرفت وانیلا قبل از مود با مود ساخته‌شده توسط مودکرفت" />
</div>

---

## تصویر زنده استودیوی Next.js 15

<div align="center">
  <img src="assets/modcraft-studio-ui.png" width="100%" alt="تصویر زنده استودیوی Next.js 15 مودکرفت" />
</div>

---

## راهنمای نصب و اجرا

<div dir="ltr" align="left">

```bash
git clone https://github.com/arshiaseyedjalili/ModCraft.git
cd ModCraft
python3 -m venv .venv && source .venv/bin/activate
pip install -e ".[all,dev]"

# نمایش ماتریس تمام نسخه‌های ماینکرفت و فلگ‌های API
modcraft versions
modcraft versions --mc 1.21.4

# ساخت پروژه کامل و آماده کامپایل مود روی هر نسخه و لودر
modcraft init obsidian_forge --name "Obsidian Forge" --mc 1.21.4 --loader fabric --out ./out/obsidian_forge

# کامپایل از Blueprint به هر نسخه دلخواه دیگر (مثلاً NeoForge 1.21.5)
modcraft blueprint --spec examples/obsidian_forge.blueprint.json --mc 1.21.5 --loader neoforge --out ./out/neoforge_1215

# دریافت گزارش دقیق پورت بین نسخه‌ها
modcraft port ./out/obsidian_forge --to-mc 1.21.5 --to-loader neoforge

# اسکن پوشه mods برای تداخل لودر، بازه SemVer و برخورد Mixin
modcraft scan ./mods --mc 1.21.4 --loader fabric

# اجرای سرور FastAPI و استودیوی وب Next.js 15
modcraft serve --port 8080
cd web && npm install && npm run dev
```

</div>

---

## تست و اعتبارسنجی

- **۱۵ تست خودکار Pytest (`15/15 Passing`)** شامل تست ساخت پروژه روی ۹ ترکیب مختلف نسخه و لودر (`1.12.2` تا `1.21.5`)، بازه‌های SemVer/Maven، تداخل Mixin، پورت بین‌نسخه‌ای و RAG محلی.
- **بیلد بدون خطای Next.js 15 (`npm run build`)** با TypeScript Strict.

---

## طراح و توسعه‌دهنده

طراحی و پیاده‌سازی توسط **[عرشیا سیدجلیلی (`ArshiaAi`)](https://github.com/arshiaseyedjalili)** — مهندس و پژوهشگر هوش مصنوعی · *پسر هوش مصنوعی ایران*.  
منتشرشده تحت مجوز [MIT](LICENSE).

</div>
