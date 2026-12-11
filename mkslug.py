
import secrets, os, datetime
os.makedirs("/home/sprite/work/calendar", exist_ok=True)
p = "/home/sprite/work/calendar/slug.txt"
if not os.path.exists(p):
    open(p, "w").write(secrets.token_urlsafe(10).replace("-", "a").replace("_", "b"))
print(open(p).read().strip())
