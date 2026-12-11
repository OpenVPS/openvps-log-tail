# openvps-log-tail

أداة صغيرة تقرا ملف لوج أو تتابعه لحظة بلحظة، مع فلترة بالمستوى أو بـ regex، ومخرجات JSON لو حبيت، وبتتعامل مع تدوير اللوج من غير ما تقف. بايثون 3 بدون مكتبات.

Reads a log file or follows it live, with level filtering, a regex filter, JSON output and log-rotation handling. Pure Python 3, no dependencies. It is the `tail -f` you actually want when you are chasing an error.

## التثبيت / Install

```bash
git clone https://github.com/OpenVPS/openvps-log-tail.git
cd openvps-log-tail
```

## الاستخدام / Usage

```bash
# آخر 50 سطر
python3 log_tail.py /var/log/app.log --lines 50

# تابع اللوج واعرض الأخطاء بس
python3 log_tail.py /var/log/app.log --follow --level error

# فلتر بـ regex (مش حساس لحالة الحروف)
python3 log_tail.py /var/log/app.log --lines 200 --grep 'timeout|refused'

# JSON لكل سطر عشان تحلله بسكريبت
python3 log_tail.py /var/log/app.log --lines 100 --json
```

- `--lines`: عدد السطور اللي تظهر في الأول (الافتراضي 20، و0 معناها ابدأ من آخر الملف) / initial lines, default 20.
- `--follow`: يفضل مفتوح ويطبع الجديد زي `tail -f` / follow new lines.
- `--level`: debug, info, warn, error, critical / only lines with this level.
- `--grep`: regex للفلترة، مش حساس لحالة الحروف إلا لو ضفت `--case` / regex filter.
- `--json`: كل سطر يطلع object فيه الملف ورقم السطر والمستوى والنص / one JSON object per line.

مثال المخرجات / Output:

```
{"file": "/var/log/app.log", "line": 4021, "level": "error", "text": "ERROR db refused"}
```

## التدوير / Rotation

في وضع `--follow` الأداة بتراقب الـ inode، فلو اللوج اتدوّر (`app.log` بقى `app.log.1` وملف جديد بدأ) بتفتح الملف الجديد وتكمل، ولو الملف اتفضّى في مكانه بترجع من الأول. جرّبناها مع `mv` وملف جديد.

In `--follow` mode the tool watches the inode: when the log is rotated to `app.log.1` and a new file appears it reopens the new file, and when the file is truncated in place it starts from the top again. Tested with `mv` plus a fresh file.

## ملحوظة / Note

لو الملف مش موجود مع `--follow`، الأداة تستنى لحد ما يتعمل. من غير `--follow` بترجع كود خروج 2 على طول.

With `--follow`, a missing file is waited for until it appears. Without it, a missing file exits 2.

## الترخيص / License

MIT
