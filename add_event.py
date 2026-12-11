#!/usr/bin/env python3
import json, sys, subprocess, uuid
path = "/home/sprite/work/calendar/events.json"
d = json.load(open(path))
e = json.loads(sys.argv[1])
e.setdefault("id", uuid.uuid4().hex[:16])
d["events"].append(e)
json.dump(d, open(path, "w"), indent=2)
print(subprocess.run(["/bin/bash", "/home/sprite/work/calendar/update.sh"], capture_output=True, text=True).stdout)
