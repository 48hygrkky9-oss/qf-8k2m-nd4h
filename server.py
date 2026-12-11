
import http.server, socketserver, os, json, datetime

BASE = "/home/sprite/work/calendar"
FEED = os.path.join(BASE, "feed.ics")
SLUG = open(os.path.join(BASE, "slug.txt")).read().strip()

class H(http.server.BaseHTTPRequestHandler):
    def log_message(self, *a): pass
    def do_GET(self):
        path = self.path.split("?")[0].strip("/")
        if path in (SLUG + ".ics",):
            try:
                body = open(FEED, "rb").read()
            except Exception:
                body = b"BEGIN:VCALENDAR\r\nVERSION:2.0\r\nEND:VCALENDAR\r\n"
            self.send_response(200)
            self.send_header("Content-Type", "text/calendar; charset=utf-8")
            self.send_header("Content-Disposition", 'inline; filename="olly.ics"')
            self.send_header("Cache-Control", "no-cache, max-age=0")
            self.send_header("Access-Control-Allow-Origin", "*")
            self.send_header("Content-Length", str(len(body)))
            self.end_headers()
            self.wfile.write(body)
            return
        if path in ("", SLUG, SLUG + ".html"):
            feed = open(FEED, encoding="utf-8", errors="ignore").read()
            n = feed.count("BEGIN:VEVENT")
            subs = "https://" + (self.headers.get("X-Forwarded-Host") or self.headers.get("Host") or "olly-pool-2618496a-zjdv.sprites.app") + "/" + SLUG + ".ics"
            html = """<!doctype html><html><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>Olly Calendar</title>
<style>body{font-family:-apple-system,system-ui,sans-serif;background:#0e0e10;color:#eee;padding:28px;line-height:1.5;max-width:620px;margin:auto}
h1{font-size:22px}code{background:#1e1e22;padding:8px 10px;border-radius:8px;display:block;word-break:break-all;font-size:13px;color:#7fd}
a{color:#7fd}.m{color:#999;font-size:14px}</style></head><body>
<h1>Olly live calendar</h1>
<p class="m">%d event(s) in the feed. Updated whenever you tell Olly.</p>
<p>Subscribe URL (paste into Google Calendar &rarr; Other calendars &rarr; From URL, or iPhone Calendar &rarr; Add Calendar &rarr; Add Subscription Calendar):</p>
<code>%s</code>
<p><a href="/%s.ics">view raw .ics</a></p></body></html>""" % (n, subs, SLUG)
            b = html.encode()
            self.send_response(200)
            self.send_header("Content-Type", "text/html; charset=utf-8")
            self.send_header("Content-Length", str(len(b)))
            self.end_headers()
            self.wfile.write(b)
            return
        self.send_response(404); self.end_headers(); self.wfile.write(b"not found")

socketserver.ThreadingTCPServer.allow_reuse_address = True
with socketserver.ThreadingTCPServer(("0.0.0.0", 8000), H) as s:
    s.serve_forever()
