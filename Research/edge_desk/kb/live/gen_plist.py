import os
D = os.path.dirname(os.path.abspath(__file__)); LT, GT = chr(60), chr(62)
def tag(name, val): return f"{LT}{name}{GT}{val}{LT}/{name}{GT}"
items = []
for wd in range(1, 6):
    for h in range(13, 24):
        for m in range(0, 60, 10):
            items.append("    " + LT + "dict" + GT + tag("key", "Weekday") + tag("integer", wd) + tag("key", "Hour") + tag("integer", h) + tag("key", "Minute") + tag("integer", m) + LT + "/dict" + GT)
cmd = "cd " + D + " &amp;&amp; /opt/homebrew/bin/python3 dipday.py tick"
lines = [LT + '?xml version="1.0" encoding="UTF-8"?' + GT,
         LT + '!DOCTYPE plist PUBLIC "-//Apple//DTD PLIST 1.0//EN" "http://www.apple.com/DTDs/PropertyList-1.0.dtd"' + GT,
         LT + "!-- Edge Desk live book stage 1: DIPDAY on Alpaca PAPER, approved by Rajiv 15 Oct 2026. Every 10 minutes 13:00 to 23:50 UK on weekdays; the runner acts only inside its New York windows. --" + GT,
         LT + 'plist version="1.0"' + GT, LT + "dict" + GT,
         "  " + tag("key", "Label") + tag("string", "com.rajiv.edgedesk.dipday"),
         "  " + tag("key", "ProgramArguments"),
         "  " + LT + "array" + GT + tag("string", "/bin/zsh") + tag("string", "-c") + tag("string", cmd) + LT + "/array" + GT,
         "  " + tag("key", "StartCalendarInterval"), "  " + LT + "array" + GT] + items + ["  " + LT + "/array" + GT,
         "  " + tag("key", "StandardOutPath") + tag("string", os.path.join(D, "launchd.out")),
         "  " + tag("key", "StandardErrorPath") + tag("string", os.path.join(D, "launchd.err")),
         "  " + tag("key", "RunAtLoad") + LT + "false/" + GT, LT + "/dict" + GT, LT + "/plist" + GT]
open(os.path.join(D, "com.rajiv.edgedesk.dipday.plist"), "w").write("\n".join(lines) + "\n"); print("written", len(items), "times")
