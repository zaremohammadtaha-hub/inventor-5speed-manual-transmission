# S5M — گیربکس دستی ۵ سرعت (5-Speed Manual Transmission)

**گیربکس دستی ۵ سرعت با درگیری دائم (constant-mesh)، سه سینکرونایزر، دنده عقبِ بدون سینکرونایزر و انتخاب‌گر الگوی H — شامل مدل کامل CAD، ۱۹ شیت نقشه و بستهٔ صحت‌سنجی صادقانه.**

![نمای ایزومتریک اسمبلی گیربکس ۵ سرعت](media/hero.png)

![Autodesk Inventor 2027](https://img.shields.io/badge/Autodesk%20Inventor-2027-FF6A00)
![Status](https://img.shields.io/badge/status-Rev%20A.4%20%C2%B7%20release%20NO--GO%20at%20525%20N%C2%B7m-critical)
![License](https://img.shields.io/badge/license-not%20specified-lightgrey)

[English](README.md) | [فارسی](README.fa.md)

---

## نگاه کلی

| | |
|---|---|
| **کد پروژه** | S5M (اسمبلی اصلی `S5M-000`) |
| **نوع** | گیربکس دستی ۵ سرعت با درگیری دائم: ۳ سینکرونایزر (1/2، 3/4، 5th)، دنده ۴ مستقیم، دنده عقبِ لغزشی بدون سینکرونایزر با قفل فنری، پوستهٔ آلومینیومی دو تکه، ۴ شفت انتخاب دنده و صفحهٔ گیت H |
| **بازنگری** | CAD **Rev A.4** (۲۰۲۶-۱۲-۲۴) — بازطراحی عملکردی انتخاب‌گر دنده |
| **ابزار** | Autodesk Inventor Professional 2027 · واحدها: mm، N·m، درجه |
| **فایل پروژه** | [`cad/5Speed_Manual_Transmission.ipj`](cad/5Speed_Manual_Transmission.ipj) |
| **طراح** | Taha Zare |

> ### حکم مهندسی
> **تحویلی سینماتیکی کامل است؛ اما اعتبارسنجی طراحی مشروط است و در گشتاور طراحی 525 N·m حکم RELEASE NO-GO (عدم آزادسازی) صادر شده است.**
> دنده یک، قطار دنده عقب، تغییرشکل شفت‌ها و گیرِ کنسولیِ پین هرزگردِ دنده عقب در بررسی مقاومت رد می‌شوند. **FEA و Dynamic Simulation اجرا نشده‌اند.** جزئیات در بخش [وضعیت، محدودیت‌ها و موارد باز](#وضعیت-محدودیتها-و-موارد-باز).

---

## معرفی

این مخزن مدل کامل Autodesk Inventor یک گیربکس دستی ۵ سرعت را در بر می‌گیرد که برای گشتاور ورودی 350 N·m (ضریب سرویس 1.5 ← **گشتاور طراحی 525 N·m**، حداکثر دور ورودی 6500 rpm) طراحی شده است:

- **قطار دنده** — دنده‌های مارپیچ جلو (mₙ = 3.5 mm، αₙ = 20°، β = 20°) با فاصلهٔ مرکزی 126.637 mm بین ورودی و شفت میانی؛ دنده ۴ مستقیم؛ قطار دنده عقب ساده با هرزگرد لغزشی.
- **سینکرونایزرها** — یک طراحی مشترک (توپی دندانه‌ای ۲۴ دندانه، آستین ۲۴ زبانه، مخروط میانگین Ø62 با زاویه ۷°) برای جفت‌دنده‌های 1/2، 3/4 و 5th.
- **انتخاب‌گر دنده** — چهار ریل Ø12، سه پین اینترلاک، هشت توپی/فنر دتنتنت، قفل فنری دنده عقب و (در Rev A.4) انتخاب‌گر بازطراحی‌شده با شیارهای محاسبه‌شدهٔ گیت H، مفصل کروی اهرم، برجک توخالی و یوک‌های دو زبانه.
- **پوسته** — بدنهٔ پایین از جنس AlSi10Mg ریختگی + درپوش بالا، تقسیم در Z = 0، ضخامت دیواره ۷ mm.
- **تحویلی‌ها** — ۶۰ قطعهٔ ساختنی/سخت‌افزار + ۱۰ زیراسمبلی + اسمبلی اصلی، ۱۹ شیت نقشه (`S5M-D01…D19`)، ۷ پیکربندی حالت ذخیره‌شده، ریگ عملکردی انتخاب‌گر، نتایج سینماتیکی و ۲۲ گزارش اعتبارسنجی.

این پروژه یک **تحویلی طراحی CAD/سینماتیک** است، نه محصول آزادشده و اعتبارسنجی‌شده؛ خودِ مستندات، ناکامی‌ها را به‌صراحت بیان می‌کنند.

---

## مشخصات کلیدی

| پارامتر | مقدار |
|---|---|
| گشتاور ورودی / ضریب سرویس / گشتاور طراحی | 350 N·m / 1.5 / **525 N·m** |
| حداکثر دور ورودی | 6500 rpm |
| دنده‌های جلو | مارپیچ، mₙ = 3.5 mm، αₙ = 20°، β = 20°، b = 34…45 mm |
| تعداد دندانه — ورودی / خوشهٔ شفت میانی | ورودی z26؛ شفت میانی z42، z37 (سوم)، z30 (دوم)، z21 (اول)، z45 (پنجم)، z20 (پینیون عقب) |
| تعداد دندانه — دنده‌های خروجی | z31 (سوم)، z38 (دوم)، z47 (اول)، z23 (پنجم)، z45 ساده (عقب) |
| فاصلهٔ مرکزی (ورودی – شفت میانی) | 126.637 mm |
| قطار دنده عقب | ساده m 3.5، α 25°، b 40؛ z20 شفت میانی – z18 هرزگرد – z45 خروجی؛ فاصله‌ها 66.5 و 110.25 mm؛ کورس هرزگرد 49 mm |
| سینکرونایزرها | طراحی مشترک: توپی ۲۴ دندانه، آستین ۲۴ زبانه، مخروط میانگین Ø62 / 7°، کورس طراحی 9.5 mm (تحقق‌یافته 8.8 mm) |
| بلبرینگ‌ها | 7207 (جلوی ورودی، 35×72×17)؛ 2× 30207 (شفت میانی، 35×72×18.25)؛ 30208 (عقب خروجی، 40×80×19.75)؛ سوزنی K20×26×17؛ 4× K40×48×20؛ K25×33×20 |
| کاسه‌نمدها | 35×52×7 (جلوی ورودی)، 38×62×8 (عقب خروجی) |
| ریل‌های انتخاب دنده | ۴ ریل Ø12 در Z = 100؛ Y = −45 (1/2)، −15 (3/4)، +15 (پنجم)، +45 (عقب) |
| ابعاد پوسته | X −12…522، Y −232…112، Z −110…122 mm؛ تقسیم در Z = 0؛ AlSi10Mg |
| روان‌کار | 75W-90 API GL-4، حدود 1.6 لیتر (**از GL-5 استفاده نشود**) |
| مواد | دنده‌ها 18CrNiMo7-6 · شفت‌ها 42CrMo4 · توپی/آستین 16MnCr5 · حلقهٔ ترمز CuSn6 · پوسته AlSi10Mg · واشر 0.5 mm الیافی · پیچ‌ها گرید 10.9 |

### نسبت‌ها و حالت‌های عملکرد

| دنده | نسبت | دور خروجی در ورودی 6500 rpm | وضعیت آستین (1/2، 3/4، پنجم، هرزگرد عقب) |
|---|---:|---:|---|
| خلاص | — | — | 0، 0، 0، خارج |
| اول | 3.61538 | 1798 | −1، 0، 0، خارج |
| دوم | 2.04615 | 3177 | +1، 0، 0، خارج |
| سوم | 1.35343 | 4803 | 0، −1، 0، خارج |
| چهارم (مستقیم) | 1.00000 | 6500 | 0، +1، 0، خارج |
| پنجم | 0.82564 | 7873 | 0، 0، +1، خارج |
| عقب | −3.63462 | −1788 | 0، 0، 0، درگیر (هرزگرد ۴۹ mm− از خلاص) |

گیت‌های الگوی H از چپ به راست: **1/2، 3/4، پنجم، عقب** (عقب با قفل فنری محافظت می‌شود).

---

## خلاصهٔ مدل و صحت‌سنجی

**ساخته و بررسی‌شده (Rev A.4):**

- **BOM** — ۷۱ ردیف، ۶۰ شماره‌قطعهٔ مؤلفه‌ای، ۲۰۲ قطعهٔ مؤلفه‌ای (به‌علاوه ۱۰ زیراسمبلی ماژولی و اسمبلی اصلی)؛ همه روی دیسک موجودند: ۶۰ فایل `.ipt` + ۱۰ فایل `.iam` ماژولی + ۱ فایل `.iam` اصلی.
- **اسمبلی اصلی** — `cad/11_Main_Assembly/5Speed_Manual_Transmission.iam`: ۶۰ رخداد، ۱۶۷ قید، تنها بدنهٔ پایین زمین‌شده. آزمون سینماتیکی نسبت‌ها PASS (نسبت‌های جدول بالا، کورس آستین 8.8 mm)؛ هر ۷ پیکربندی حالت ذخیره‌شده تأیید شدند.
- **ریگ عملکردی انتخاب‌گر** — `cad/13_Simulation/Selector_Rig/Selector_Rig.iam`: ۱۲ پوز / ۸۴۰ بررسی تداخل، صفر ناکامی ناخواسته. گیت عقب با بیرون‌آمدن پلانجر قفل (508 mm³) مسدود و با عقب‌نشینی 15.5 mm آزاد است.
- **تداخل هدفمند سه‌بعدی** — ۳۷۹ ردیف آزمون شامل ۳۶۲ آزمون متمایز (اسمبلی، جفت نامرتب)، همگی PASS با 0.0 mm³ (حالت‌های اصلی Rev A.2، `S5M-310` با ۱۹۳ جفت، `S5M-308` با ۸۰ جفت، پین/واشر حالت اصلی با ۳۶ جفت).
- **نقشه‌ها** — ۱۹ شیت IDW + PDF همراه با مانیفست ابعاد در `cad/12_Drawings/`؛ PDF یکپارچه در [`drawings/S5M_Drawing_Package.pdf`](drawings/S5M_Drawing_Package.pdf).

**مستندات شاهد:** [`Final_Engineering_Report.md`](docs/validation/Final_Engineering_Report.md)، [`RevA4_Selector_Functional_Report.md`](docs/validation/RevA4_Selector_Functional_Report.md)، [`RevA3_CAD_Closure_Report.md`](docs/validation/RevA3_CAD_Closure_Report.md)، [`RevA3_Analysis_Closure.md`](docs/validation/RevA3_Analysis_Closure.md)، [`State_Config_Verification.md`](docs/validation/State_Config_Verification.md)، [`BOM_Reconciliation.md`](docs/design_basis/BOM_Reconciliation.md).

---

## وضعیت، محدودیت‌ها و موارد باز

> **آمادهٔ آزادسازی نیست.** این بخش عمداً صریح نوشته شده است؛ محاسبات کامل در گزارش‌های اعتبارسنجی موجود است.

**ناکامی‌های مقاومت / طراحی در 525 N·m:**

- مقاومت دنده اول و دنده عقب **FAIL**؛ تغییرشکل شفت‌ها **FAIL**.
- گیرِ کنسولی پین هرزگرد عقب: **SF = 0.63**، تغییرشکل 0.513 mm، سقف گشتاور حدود 102 N·m. هیچ قطار دنده عقبی در بستهٔ فعلی و روی محورهای موجود در 525 N·m قبول نمی‌شود (هرزگرد دندانه‌دار دو رینگی پیشنهاد شد اما **پیاده‌سازی نشد**).

**عملکردی که بسته نشده:**

- درگیری مستقیم دنده عقب با کورس ۴۹ mm اهرم با اهرم صلب **امکان‌پذیر نیست**؛ گیت عقب Rev A.4 برای ورودی **رلهٔ 12.2 mm** اندازه‌بندی شده و آن رله **مدل نشده است**.
- حرکت فیزیکی اینترلاک **بررسی نشده است**.
- قاعدهٔ iLogic با نام `Select_Gear.iLogic` به‌صورت فایل تحویل شده، اما اجرای بومی آن در Inventor **بررسی نشده است**.

**تحلیل‌های انجام‌نشده:**

- **FEA اجرا نشده** و **Dynamic Simulation اجرا نشده** (گزارش FEA یک سند برنامه‌ریزی/تخمین است، نه نتیجهٔ تحلیل).

**شکاف‌های اسمبلی/BOM:**

- اسمبلی اصلی یک **مستر سینماتیکی تخت** است: ۶۰ رخداد از ۴۴ شماره‌قطعهٔ متمایز؛ ۱۰ زیراسمبلی ماژولی را **در خود جای نمی‌دهد**. **۱۴۲ قطعهٔ طراحی در اسمبلی اصلی نیستند**؛ زیراسمبلی‌های مستقل ۲۲۲ رخداد دارند (`S5M-310`: 94، `S5M-308`: 36). به [`BOM_Reconciliation.md`](docs/design_basis/BOM_Reconciliation.md) مراجعه کنید.
- **سخت‌افزار جای‌گذاری‌نشده** (فقط به‌صورت IPT تحویل شده): S5M-412 ×4 و S5M-414 ×4 (پیچ‌های فلنج خروجی)، S5M-418 ×2 و S5M-419 ×2 (حلقه‌های فنری)، به‌علاوه S5M-410 ×16 (منسوخ).

**شکاف‌های نقشه/مستندات:**

- نقشه‌ها **آمادهٔ تولید نیستند**: ۸ شیت از ۱۹ شیت ابعاد خودکار ندارند؛ نمای مقطع/جزئیات و بالون وجود ندارد.
- تداخل کل اسمبلی در یک فراخوانی **بررسی نشده** (تنها آزمون‌های هدفمند جفتی/حالتی که در بالا آمد اجرا شده‌اند).

---

## ساختار مخزن

```text
inventor-5speed-manual-transmission/
├─ cad/                              پروژهٔ بومی Inventor
│  ├─ 5Speed_Manual_Transmission.ipj
│  ├─ 01_Input_Shaft … 09_Housing/   فایل‌های .ipt بر اساس زیرسیستم
│  ├─ 10_Subassemblies/              ۱۰ زیراسمبلی .iam
│  ├─ 11_Main_Assembly/              5Speed_Manual_Transmission.iam
│  ├─ 12_Drawings/                   ۱۹ فایل .idw + ۱۹ مانیفست *.dims.json
│  └─ 13_Simulation/                 پیکربندی حالت‌ها، ریگ انتخاب‌گر، نتایج سینماتیکی
├─ automation/                       Build_Scripts/، Validation_Scripts/، iLogic_Rules/
├─ docs/                             SOURCE_README.md، design_basis/، validation/
├─ drawings/                         S5M_Drawing_Package.pdf، sheets/*.pdf، Drawing_Index.md
├─ exports/                          5Speed_Manual_Transmission.step، README_Exports.md، مانیفست
└─ media/                            hero.png، screenshots/*.png، videos/*.mp4
```

> [README اصلی پروژه](docs/SOURCE_README.md) و گزارش‌های اعتبارسنجی بر اساس چیدمان پوشه‌های اولیه نوشته شده‌اند. نگاشت: `00_Design_Basis/` ← `docs/design_basis/`، `15_Validation_Reports/` ← `docs/validation/`، `14_Automation/` ← `automation/`، `16_Exports/` ← `exports/` + `drawings/` + `media/`، و همهٔ پوشه‌های شماره‌دار CAD زیر `cad/` قرار دارند. لینک‌های نسبی داخل `cad/` حفظ شده‌اند تا Inventor مدل را همان‌طور که هست باز کند.

موارد مستثنی‌شده از انتشار: پوشهٔ موقت `work/`، لاگ‌های بیلد، `OldVersions/`، `*.bak`، `*.000N.*`، داشبوردهای پیشرفت و فایل‌های پشتیبان.

---

## تحویلی‌ها

| تحویلی | مسیر |
|---|---|
| بستهٔ نقشه‌ها (۱۹ شیت، PDF) | [`drawings/S5M_Drawing_Package.pdf`](drawings/S5M_Drawing_Package.pdf) · فهرست: [`drawings/Drawing_Index.md`](drawings/Drawing_Index.md) |
| STEP اسمبلی (حدود ۵۲ مگابایت) | [`exports/5Speed_Manual_Transmission.step`](exports/5Speed_Manual_Transmission.step) · توضیحات: [`exports/README_Exports.md`](exports/README_Exports.md) |
| لیست قطعات (BOM) | [`docs/design_basis/BOM.csv`](docs/design_basis/BOM.csv) · [`BOM.md`](docs/design_basis/BOM.md) · [`BOM_Reconciliation.md`](docs/design_basis/BOM_Reconciliation.md) |
| مبانی طراحی | [`Design_Specification.md`](docs/design_basis/Design_Specification.md) · [`Assembly_and_Service_Manual.md`](docs/design_basis/Assembly_and_Service_Manual.md) · [`Parameter_Register.csv`](docs/design_basis/Parameter_Register.csv) · [`Assumption_Register.csv`](docs/design_basis/Assumption_Register.csv) · [`Engineering_Calculations.xlsx`](docs/design_basis/Engineering_Calculations.xlsx) |
| حکم مهندسی | [`docs/validation/Final_Engineering_Report.md`](docs/validation/Final_Engineering_Report.md) |
| گشتاور / تنش / حرکت / برنامهٔ FEA | [`Torque_Report.md`](docs/validation/Torque_Report.md) · [`Stress_Report.md`](docs/validation/Stress_Report.md) · [`Motion_Report.md`](docs/validation/Motion_Report.md) · [`FEA_Report.md`](docs/validation/FEA_Report.md) |
| طراحی انتخاب‌گر و سینکرونایزر | [`Selector_Synchronizer_Design.md`](docs/validation/Selector_Synchronizer_Design.md) · [`RevA4_Selector_Functional_Report.md`](docs/validation/RevA4_Selector_Functional_Report.md) |
| سوابق QA | [`QA_Report.md`](docs/validation/QA_Report.md) · [`QA_Closure_Report.md`](docs/validation/QA_Closure_Report.md) · [`RevA3_CAD_Closure_Report.md`](docs/validation/RevA3_CAD_Closure_Report.md) |
| بررسی استک پیچ‌ها | [`docs/validation/Fastener_Stack_Check.md`](docs/validation/Fastener_Stack_Check.md) |
| داده‌های شبیه‌سازی | [`cad/13_Simulation/kinematic_test_results.json`](cad/13_Simulation/kinematic_test_results.json) · [`configurations.json`](cad/13_Simulation/configurations.json) |
| تصاویر و ویدیوها | [`media/screenshots/`](media/screenshots) · [`media/videos/`](media/videos) (۲ فایل MP4 + پوستر) |
| پارامترهای اصلی | [`automation/Build_Scripts/tmt_params.py`](automation/Build_Scripts/tmt_params.py) (منبع حقیقت، فقط-خواندنی) |

---

## باز کردن مدل در Autodesk Inventor

1. مخزن را Clone کنید (یا به‌صورت ZIP دانلود و **کل پوشه** را استخراج کنید).
2. در Autodesk Inventor Professional 2027: مسیر **File → Manage → Projects** و سپس افزودن/باز کردن [`cad/5Speed_Manual_Transmission.ipj`](cad/5Speed_Manual_Transmission.ipj) (workspace = `cad/`).
3. فایل [`cad/11_Main_Assembly/5Speed_Manual_Transmission.iam`](cad/11_Main_Assembly/5Speed_Manual_Transmission.iam) را باز کنید. حالت‌های شناور در `cad/13_Simulation/Configurations/` ذخیره شده‌اند و ریگ انتخاب‌گر در `cad/13_Simulation/Selector_Rig/` است.
4. **ساختار پوشه‌های داخل `cad/` را حفظ کنید** — همهٔ فایل‌های `.iam/.ipt/.idw` با مسیر نسبی به یکدیگر ارجاع می‌دهند. اگر پیوندی پیدا نشد، مسیر جست‌وجوی پروژه را روی `cad/` تنظیم کنید یا یک‌بار در پنجرهٔ Resolve Link آن را معرفی کنید.
5. در نسخه‌های قدیمی‌تر Inventor از خروجی STEP در `exports/` استفاده کنید (فقط هندسه، بدون قید اسمبلی و نقشه). فایل‌ها با Inventor 2027 ساخته شده‌اند و در نسخه‌های قدیمی‌تر به‌صورت بومی باز نمی‌شوند.

---

## اسکریپت‌های اتوماسیون

پوشه‌های `automation/Build_Scripts/`، `automation/Validation_Scripts/` و `automation/iLogic_Rules/` شامل اسکریپت‌های Python/COM و قاعدهٔ iLogic برای ساخت و بررسی مدل هستند و **فقط برای مستندسازی فرایند و بازبینی** ارائه شده‌اند:

- این اسکریپت‌ها Inventor Professional 2027 را از طریق `win32com` هدف می‌گیرند و برای چیدمان اولیهٔ فضای کاری نویسنده نوشته شده‌اند.
- مسیرهای محلی ماشین پاک‌سازی شده‌اند (`<WORKSPACE>`، `<REPO_ROOT>`، `<USERPROFILE>`)؛ مسیرهای خروجی از چیدمان اولیه پیروی می‌کنند، نه از ساختار `cad/ drawings/ exports/` این مخزن.
- برخی ماژول‌های کمکی مشترک در مخزن قرار ندارند. پیش از هر بازتولید، انتظار تطبیق مسیرها و importها را داشته باشید.
- اسکریپت‌های بیلد پوشه‌های خروجی را بازنویسی می‌کنند — هرگز آن‌ها را روی تنها نسخهٔ CAD خود اجرا نکنید.

---

## اعتبار و مجوز

- **طراحی، مدل‌سازی CAD، تحلیل و مستندسازی:** Taha Zare.
- **اتوماسیون:** اسکریپت‌های ساخت/بررسی با Python و Inventor COM (موجود در `automation/`).
- **مجوز:** هنوز مجوزی برای این مخزن انتخاب نشده است. فایل `LICENSE` وجود ندارد؛ بنابراین به‌طور پیش‌فرض همهٔ حقوق محفوظ است. پیش از استفادهٔ مجدد یا توزیع، مجوز مناسب را اضافه کنید.
