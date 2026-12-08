// vn-bizdoc: contact sheets of a PDF (4 pages per PNG) to check layout at a glance. macOS only.
// Usage: swift scripts/pdf-sheet.swift report.pdf out-folder
import AppKit
import Foundation
import PDFKit

let args = CommandLine.arguments
guard args.count == 3, let doc = PDFDocument(url: URL(fileURLWithPath: args[1])) else {
    FileHandle.standardError.write("usage: swift pdf-sheet.swift file.pdf out-folder\n".data(using: .utf8)!)
    exit(2)
}
let out = args[2]
try FileManager.default.createDirectory(atPath: out, withIntermediateDirectories: true)
print("pages", doc.pageCount)

let w: CGFloat = 560, h: CGFloat = 792
var first = 0, sheet = 0
while first < doc.pageCount {
    let img = NSImage(size: NSSize(width: w * 4, height: h))
    img.lockFocus()
    NSColor.gray.setFill()
    NSRect(x: 0, y: 0, width: w * 4, height: h).fill()
    for k in 0..<4 where first + k < doc.pageCount {
        let thumb = doc.page(at: first + k)!.thumbnail(of: NSSize(width: w - 6, height: h - 4), for: .mediaBox)
        let r = NSRect(x: CGFloat(k) * w + 3, y: 2, width: w - 6, height: h - 4)
        NSColor.white.setFill()
        r.fill()
        thumb.draw(in: r)
    }
    img.unlockFocus()
    sheet += 1
    let png = NSBitmapImageRep(data: img.tiffRepresentation!)!.representation(using: .png, properties: [:])!
    try png.write(to: URL(fileURLWithPath: "\(out)/sheet\(sheet).png"))
    first += 4
}
