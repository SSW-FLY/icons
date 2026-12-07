import AppKit
let args = CommandLine.arguments
let app = args[1]
let img: NSImage? = args.count > 2 ? NSImage(contentsOfFile: args[2]) : nil  // no image => restore original
let ok = NSWorkspace.shared.setIcon(img, forFile: app, options: [])
print(ok ? "ok" : "failed")
exit(ok ? 0 : 1)
