# تشغيل Jarvis محليًا (دليل عربي)

هذا الدليل لتشغيل الواجهة والخادم محليًا على جهازك. يلزم Node.js 20 أو أحدث وPython 3.11 أو أحدث. لا تحتاج مفتاحًا لتشغيل الواجهة والخادم، لكن الردود الذكية تحتاج مفتاح مزود. يدعم المشروع Gemini أولًا (مع خطة مجانية وفق حدود Google المتاحة لحسابك)، وOpenAI كخيار احتياطي.

## Windows (PowerShell)

افتح مجلد المشروع بعد تنزيله من GitHub، ثم شغّل الأوامر التالية من جذر المشروع.

### 1. إعداد البيئة

```powershell
Copy-Item .env.example .env
notepad .env
```

للتفعيل المجاني: افتح [Google AI Studio](https://aistudio.google.com/app/apikey)، أنشئ مفتاح Gemini، ثم ضعه في `GEMINI_API_KEY` داخل `.env`. اترك `GEMINI_MODEL=gemini-2.5-flash` كما هو مبدئيًا. لا ترسل المفتاح لأحد ولا تضعه في ملفات الواجهة أو في Git. الخطة المجانية وحدودها وتوفر النموذج تخضع لشروط Google وبلد الحساب. الواجهة تستخدم `http://localhost:8000` افتراضيًا؛ إذا غيّرت العنوان، أنشئ `frontend/.env.local` وضع فيه `NEXT_PUBLIC_API_URL=http://localhost:8000` (عدّل العنوان حسب إعدادك). عند النشر، اجعل `NEXT_PUBLIC_API_URL` عنوان خادم API العام عبر HTTPS، واضبط `CORS_ORIGINS` في الخادم على عنوان الواجهة الدقيق، مثل `https://your-app.example`؛ افصل أكثر من عنوان بفاصلة. لا تستخدم `*` كإعداد إنتاجي.

### 2. تشغيل الواجهة

في نافذة PowerShell أولى:

```powershell
npm install --prefix frontend
npm run dev --prefix frontend
```

اتركها تعمل، وافتح نافذة PowerShell ثانية في مجلد المشروع.

### 3. تشغيل الخادم

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -r backend/requirements.txt
python -m uvicorn backend.app.main:app --reload --port 8000
```

إذا منع PowerShell تفعيل البيئة، شغّل هذا الأمر في النافذة الحالية فقط ثم أعد أمر التفعيل:

```powershell
Set-ExecutionPolicy -Scope Process -ExecutionPolicy Bypass
```

### 4. فتح التطبيق والتحقق

- التطبيق: http://localhost:3000
- فحص الخادم: http://localhost:8000/health
- وثائق API التفاعلية: http://localhost:8000/docs

من PowerShell، يمكنك اختبار الفحص الصحي:

```powershell
Invoke-RestMethod http://localhost:8000/health
```

## macOS أو Linux

من جذر المشروع، جهّز البيئة وثبّت التبعيات:

```bash
cp .env.example .env
# عدّل .env وضع GEMINI_API_KEY من Google AI Studio
npm install --prefix frontend
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -r backend/requirements.txt
```

شغّل كل خدمة في نافذة طرفية منفصلة:

```bash
npm run dev --prefix frontend
```

```bash
source .venv/bin/activate
python -m uvicorn backend.app.main:app --reload --port 8000
```

ثم افتح http://localhost:3000.

## تثبيت جارفيس على الهاتف

بعد نشر الواجهة على عنوان HTTPS وفتحها في Chrome على Android:
1. افتح رابط جارفيس في Chrome.
2. افتح قائمة المتصفح ⋮.
3. اختر **إضافة إلى الشاشة الرئيسية** أو **تثبيت التطبيق** إذا ظهر الخيار.
4. افتح جارفيس من الأيقونة مثل أي تطبيق.

التثبيت يضيف اختصارًا/تجربة تطبيق ويب؛ لا يعني أن المساعد يعمل في الخلفية أو يستمع لك والهاتف مغلق. يلزم أن يكون الخادم ومزود الذكاء الاصطناعي متاحين حتى تعمل المحادثة.

## تسجيل الدخول والصوت والبيانات

- إذا ظهرت صفحة تسجيل الدخول أو إنشاء الحساب، أنشئ حسابًا للاستخدام المحلي.
- ملف SQLite ينشأ عند تشغيل الخادم في `data/jarvis.db` إذا كانت قاعدة البيانات مهيأة في النسخة التي تستخدمها. احتفظ بنسخة احتياطية منه عند الحاجة، ولا ترفعه إلى Git.
- الإدخال الصوتي يعتمد على دعم المتصفح وطلب إذن الميكروفون. استخدم localhost أو HTTPS؛ وقد لا تدعم بعض المتصفحات التعرف على الكلام أو العربية.
- للحصول على ردود فعلية: اضبط `GEMINI_API_KEY` في `.env` ثم أعد تشغيل الخادم. لا يحتاج المتصفح إلى المفتاح؛ الاتصال يتم من الخادم فقط. إذا لم تضف Gemini أو OpenAI فسيعرض جارفيس رسالة توضح أن المحرك غير مفعّل.

## استكشاف الأخطاء

- **`npm` أو `python` غير معروف:** ثبّت Node.js وPython وأعد فتح الطرفية للتأكد من تحديث PATH.
- **المنفذ 3000 أو 8000 مستخدم:** أوقف العملية القديمة أو اختر منفذًا آخر للخادم، ثم حدّث `NEXT_PUBLIC_API_URL` في `frontend/.env.local` ليتطابق معه.
- **الواجهة لا تتصل بالخادم:** تأكد من تشغيل الخادمين في نافذتين، وافحص `/health`. إذا غيّرت عنوان API، تحقق من قيمة `NEXT_PUBLIC_API_URL` ثم أعد تشغيل Next.js. عند استخدام نطاقات مختلفة، أضف نطاق الواجهة كاملًا إلى `CORS_ORIGINS` في الخادم.
- **أخطاء المكتبات:** من جذر المشروع أعد تشغيل `npm install --prefix frontend`، ثم فعّل `.venv` وأعد `python -m pip install -r backend/requirements.txt`.
- **خطأ من Gemini:** راجع `GEMINI_API_KEY` و`GEMINI_MODEL` في `.env`، وتأكد من تفعيل النموذج وتوفر الحصة المجانية لحسابك. أعد تشغيل الخادم بعد أي تعديل.
- **الميكروفون لا يعمل:** اسمح بالوصول إليه من إعدادات المتصفح، واستخدم متصفحًا يدعم Web Speech API. يظل بإمكانك الكتابة يدويًا.

## تنبيه
هذا مشروع تطوير محلي أولي، وليس إعداد نشر إنتاجي. لم يُجرَ تشغيل أو اختبار آلي على جهاز المستخدم من خلال هذا الدليل. قبل نشره للآخرين، يلزم اختبار المسارات الفعلية، وإعداد HTTPS، وحماية الأسرار والبيانات والنسخ الاحتياطية.
