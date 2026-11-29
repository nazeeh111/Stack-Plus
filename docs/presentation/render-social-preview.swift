import AppKit

// From the repository root: swift docs/presentation/render-social-preview.swift
let width = 1280
let height = 640
let paper: UInt32 = 0xF2EAD7
let ink: UInt32 = 0x24231D
let route: UInt32 = 0xBD3E28
let quiet: UInt32 = 0x8A7D67

let canvas = CGContext(
    data: nil, width: width, height: height, bitsPerComponent: 8, bytesPerRow: width * 4,
    space: CGColorSpace(name: CGColorSpace.sRGB)!, bitmapInfo: CGImageAlphaInfo.noneSkipLast.rawValue
)!

func color(_ hex: UInt32) -> NSColor {
    NSColor(
        srgbRed: CGFloat((hex >> 16) & 255) / 255,
        green: CGFloat((hex >> 8) & 255) / 255,
        blue: CGFloat(hex & 255) / 255,
        alpha: 1
    )
}

func point(_ x: CGFloat, _ y: CGFloat) -> CGPoint {
    CGPoint(x: x, y: CGFloat(height) - y)
}

func block(_ x: CGFloat, _ y: CGFloat, _ w: CGFloat, _ h: CGFloat, _ shade: UInt32) {
    canvas.setFillColor(color(shade).cgColor)
    canvas.fill(CGRect(x: x, y: CGFloat(height) - y - h, width: w, height: h))
}

func circle(_ x: CGFloat, _ y: CGFloat, _ radius: CGFloat, fill: UInt32, stroke: UInt32? = nil) {
    let rect = CGRect(x: x - radius, y: CGFloat(height) - y - radius, width: radius * 2, height: radius * 2)
    canvas.setFillColor(color(fill).cgColor)
    canvas.fillEllipse(in: rect)
    if let stroke {
        canvas.setStrokeColor(color(stroke).cgColor)
        canvas.setLineWidth(7)
        canvas.strokeEllipse(in: rect)
    }
}

func line(_ points: [CGPoint], shade: UInt32, weight: CGFloat, dashes: [CGFloat] = []) {
    canvas.saveGState()
    canvas.beginPath()
    canvas.addLines(between: points)
    canvas.setStrokeColor(color(shade).cgColor)
    canvas.setLineWidth(weight)
    canvas.setLineDash(phase: 0, lengths: dashes)
    canvas.setLineJoin(.round)
    canvas.setLineCap(.round)
    canvas.strokePath()
    canvas.restoreGState()
}

func label(_ value: String, x: CGFloat, top: CGFloat, font: NSFont, shade: UInt32, spacing: CGFloat = 0) {
    let attributes: [NSAttributedString.Key: Any] = [
        .font: font,
        .foregroundColor: color(shade),
        .kern: spacing,
    ]
    let string = value as NSString
    let size = string.size(withAttributes: attributes)
    string.draw(at: CGPoint(x: x, y: CGFloat(height) - top - size.height), withAttributes: attributes)
}

block(0, 0, 1280, 640, paper)
block(76, 77, 1128, 2, ink)
block(76, 561, 1128, 2, ink)

let inputY: CGFloat = 277
let revisedY: CGFloat = 422
let divergeX: CGFloat = 928
let finishX: CGFloat = 1127

// The route stays legible in grayscale: the prior continuation is dashed.
line([point(divergeX, inputY), point(finishX, inputY)], shade: quiet, weight: 5, dashes: [9, 13])
circle(finishX, inputY, 11, fill: paper, stroke: quiet)

// Continuous segment plus a visible breakpoint shows continuity through the pivot.
line([
    point(754, inputY), point(divergeX, inputY),
    point(divergeX, revisedY), point(finishX, revisedY),
], shade: route, weight: 13)
circle(divergeX, inputY, 13, fill: paper, stroke: route)

block(630, 231, 170, 92, ink)
circle(finishX, revisedY, 42, fill: route)
line([
    point(finishX - 15, revisedY),
    point(finishX - 4, revisedY + 11),
    point(finishX + 17, revisedY - 12),
], shade: paper, weight: 7)

NSGraphicsContext.saveGraphicsState()
NSGraphicsContext.current = NSGraphicsContext(cgContext: canvas, flipped: false)

let display = NSFont(name: "DINCondensed-Bold", size: 92) ?? NSFont.systemFont(ofSize: 80, weight: .heavy)
label("Stack+", x: 75, top: 92, font: NSFont.systemFont(ofSize: 62, weight: .heavy), shade: ink, spacing: -2.5)
label("Change the plan.", x: 74, top: 201, font: display, shade: ink)
label("Keep the work.", x: 74, top: 299, font: display, shade: ink)
label("Adaptive workflows for AI agents", x: 78, top: 461, font: NSFont.systemFont(ofSize: 36, weight: .semibold), shade: ink, spacing: -0.4)
label("Skill 01", x: 653, top: 251, font: NSFont.systemFont(ofSize: 40, weight: .bold), shade: paper, spacing: -0.7)
NSGraphicsContext.restoreGraphicsState()

let result = NSBitmapImageRep(cgImage: canvas.makeImage()!)
let output = URL(fileURLWithPath: CommandLine.arguments.dropFirst().first ?? "docs/presentation/social-preview.png")
try result.representation(using: .png, properties: [:])!.write(to: output, options: .atomic)
