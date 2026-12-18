import os
D = os.path.dirname(os.path.abspath(__file__)); LT, GT = chr(60), chr(62)
def tag(n, v): return f"{LT}{n}{GT}{v}{LT}/{n}{GT}"
items = ["    " + LT + "dict" + GT + tag("key", "Weekday") + tag("integer", wd) + tag("key", "Hour") + tag("integer", h) + tag("key", "Minute") + tag("integer", mi) + LT + "/dict" + GT for wd in range(1, 6) for h, mi in ((13, 15), (21, 45))]
cmd = "cd " + D + " &amp;&amp; /opt/homebrew/bin/python3 run.py"
L = [LT + '?xml version="1.0" encoding="UTF-8"?' + GT, LT + '!DOCTYPE plist PUBLIC "-//Apple//DTD PLIST 1.0//EN" "http://www.apple.com/DTDs/PropertyList-1.0.dtd"' + GT,
     LT + "!-- Edge Desk situation room (free open weight models + Hermes), approved by Rajiv 17 Oct 2026. Weekdays 13:15 and 21:45 UK. Context only, no orders. --" + GT, LT + 'plist version="1.0"' + GT, LT + "dict" + GT,
     "  " + tag("key", "Label") + tag("string", "com.rajiv.edgedesk.situation"), "  " + tag("key", "ProgramArguments"), "  " + LT + "array" + GT + tag("string", "/bin/zsh") + tag("string", "-c") + tag("string", cmd) + LT + "/array" + GT,
     "  " + tag("key", "StartCalendarInterval"), "  " + LT + "array" + GT] + items + ["  " + LT + "/array" + GT, "  " + tag("key", "StandardOutPath") + tag("string", os.path.join(D, "launchd.out")),
     "  " + tag("key", "StandardErrorPath") + tag("string", os.path.join(D, "launchd.err")), "  " + tag("key", "RunAtLoad") + LT + "false/" + GT, LT + "/dict" + GT, LT + "/plist" + GT]
open(os.path.join(D, "com.rajiv.edgedesk.situation.plist"), "w").write("\n".join(L) + "\n")
