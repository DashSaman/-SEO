import sys
sys.dont_write_bytecode=True
try:
 import portal
 portal.open_panel()
except Exception as error:
 from pathlib import Path
 (Path(__file__).resolve().parent/'Startup-error.txt').write_text(str(error) if isinstance(error,RuntimeError) else 'اجرای پنل ممکن نشد. نسخه Python، مفسر و راهنما را بررسی کنید.',encoding='utf8')

