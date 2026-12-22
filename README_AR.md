<div dir="rtl">

# Digital Product Factory 🏭

**بتديها صورة واحدة من الـ AI، وبتطلّعلك منتج رقمي كامل: الملفات، والـ ZIP، و5 صور عرض، والسيو كله جاهز لـ Creative Fabrica.**

🇬🇧 **English:** [README.md](README.md)

- ✅ بتقص كل رسمة لوحدها وتحفظها PNG بخلفية شفافة
- ✅ بتعمل من نفس الرسومات ورق ديجيتال، يعني صورة واحدة بتديك منتجين
- ✅ بتعمل كمان لوحات حيطان بـ 5 مقاسات، وصفحات تلوين وطباعة PDF
- ✅ بتكتب اسم المنتج والقسم والوصف والتاجز والسعر
- ✅ بتراجع نفسها: عدد الرسومات، والمقاس الحقيقي، وطول الاسم، وقسم الـ AI، وأسماء الماركات

## 1) محتاج إيه
- **أداة صور:** النسخة المجانية من ChatGPT أو Gemini كفاية. (Higgsfield وغيرها شغالين برضه.)
- **برنامج يشغّل الأداة:**
  - **Claude:** الأسهل، ومحتاج اشتراك.
  - **OpenCode:** ببلاش بالموديلات المجانية، ومحتاج Python على جهازك.
- **متجر على Creative Fabrica:** بتقدّم عليه، شوف [خطوة 6](#store).

## 2) التحميل
1. دوس الزرار الأخضر **`<> Code`** ← **Download ZIP**.
2. كليك يمين على الملف ← **Extract All**.
3. هتلاقي جواه:
   - `digital-product-factory.zip` ← ده اللي بترفعه على Claude (**ماتفكّش ضغطه**)
   - `digital-product-factory/` ← نفس الأداة مفكوكة، لـ OpenCode

## 3) التركيب
**Claude:** من الشريط الجانبي **Plugins** ← **Add** ← **Upload plugin** ← اختار `digital-product-factory.zip` ← **Upload**.
> لو Claude مش بيعمل ملفات: Settings ← Capabilities ← شغّل **Code execution and file creation**.

**OpenCode (ببلاش):**
1. سطّب [Python](https://www.python.org/downloads/) وعلّم على **Add Python to PATH**.
2. سطّب [OpenCode](https://opencode.ai) واختار موديل مجاني.
3. انسخ فولدر `digital-product-factory` في `C:\Users\<اسمك>\.config\opencode\skills\`.

## 4) اعمل الرسومات
انسخ ده في أداة الصور، وغيّر الكلام اللي بين الأقواس:

<div dir="ltr">

```
A clip art sheet of 9 separate [spring garden] illustrations arranged in a 3x3 grid,
[soft watercolor], [pastel green, pink and yellow], each drawing large, filling most of its
own cell, with a clear white gap between drawings, plain pure white background,
no text, no shadows, no frames, items not touching. Square image, highest resolution.
```

</div>

راجع الصورة قبل ما تكمّل: مفيش رسمة لازقة في التانية، ومفيش كلام غريب، ومفيش حاجة شبه شخصية مشهورة.

> عايز عدد أكبر؟ اعمل كذا صورة بنفس كلمات الستايل واديهم كلهم للأداة.

## 5) اعمل المنتج
1. افتح شات جديد جوه فولدر فاضي، ارفق الصورة، واكتب:
   > /digital-product-factory اعملي كليب آرت وورق ديجيتال من الصورة دي
2. جاوب على الأسئلة (الموضوع، نوع المنتج، الستايل).
3. هيطلعلك فولدر `out` لكل منتج:

| الملف | إيه ده |
|---|---|
| `<الاسم>.zip` | الملف اللي بترفعه |
| `images/` | 5 صور عرض، الأساسية الأول |
| `listing-cf.md` | الاسم والقسم والوصف والتاجز والسعر، نسخ ولصق |
| `report.json` | لازم يقول **READY** |

**لو قالك إن الرسومات صغيرة:** كبّر الصورة الأول ([Upscayl](https://upscayl.org) ببلاش)، أو اطلب 4 رسومات في الصورة بدل 9.

<a id="store"></a>

## 6) افتح متجرك على Creative Fabrica
الموقع بيراجع طلبات المتاجر، فـ**اعمل كام منتج حلو الأول**:
1. حطهم في معرض أعمال (Behance وInstagram مقبولين)، واكتب إيميل حسابك في Creative Fabrica على الصفحة دي عشان يتأكدوا إنها بتاعتك.
2. من صفحة حسابك دوس **Open a store** واملا الطلب.
3. لو اترفض بسبب الجودة أو قلة التصميمات، تقدر تقدّم تاني بعد شهرين. ولو السبب إنهم ماتأكدوش إن المعرض بتاعك، صلّحها وقدّم على طول.

الشرح الرسمي: [How can I open a store?](https://help.creativefabrica.com/hc/en-us/articles/360015099500-How-can-I-open-a-store)

## 7) الرفع
ارفع الـ ZIP والـ 5 صور بالترتيب، وبعدين انسخ الاسم والقسم والوصف والتاجز والسعر من `listing-cf.md`.
> ⚠️ أي منتج معمول بالـ AI **لازم** يتحط في قسم الـ AI، والأداة بتكتبلك القسم الصح.

**بتكسب إزاي:** 50% من صافي السعر لو حد اشترى المنتج لوحده، ونصيب بالنقط من صندوق المشتركين لما المشتركين يستخدموا منتجاتك. مفيش دخل مضمون.

## قواعد تحافظ على متجرك
- ممنوع أي ماركة أو شخصية أو حد مشهور (Disney وHello Kitty وBarbie...)، لا في الرسم ولا في التاجز.
- ماترفعش الأمثلة اللي في الريبو، اعمل حاجتك انت.
- ماترفعش عشرات المنتجات شبه بعض.

---
**الترخيص:** استخدام شخصي. المنتجات اللي بتعملها ملكك وتقدر تبيعها، بس ممنوع بيع الأداة نفسها أو إعادة نشرها. التفاصيل في [LICENSE](LICENSE).

</div>
