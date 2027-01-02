// render.swift: bakes street.metal into height maps, traces the frames listed in a JSON job, writes 16-bit RGB (raw file/stdout) or PNG.
// Build: swiftc -O render.swift -o render      Run: render job.json
import Metal
import Foundation
import ImageIO
import CoreGraphics
import simd
struct Fr: Codable { var a: [Float]; var b: [Float]; var pan: [Float]; var slider: [Float]; var mode: Int?; var png: String?; var expo: Float? }
struct Job: Codable { var code: String; var scan: String; var W: Int; var H: Int; var spp: Int; var raw: String?; var fov: Float; var lens: Float; var expo: Float; var haze: Float; var sun: [Float]; var sunC: [Float]; var sky0: [Float]; var sky1: [Float]; var size: Int?; var frames: [Fr] }
struct Slice { var tx: Float = 0, ox: Float = 0, oy: Float = 0; var n: Int32 = 0, wrap: Int32 = 0, top: Int32 = 0; var zmax: Float = 0, pad: Float = 0 }
struct Frame { var a = SIMD4<Float>(), b = SIMD4<Float>(), pan = SIMD4<Float>(), sun = SIMD4<Float>(), sunC = SIMD4<Float>(), sky0 = SIMD4<Float>(), sky1 = SIMD4<Float>(); var slider = SIMD2<Float>(), res = SIMD2<Float>(); var off = SIMD2<UInt32>(); var s0: UInt32 = 0, ns: UInt32 = 0; var nCode: Int32 = 0, mode: Int32 = 0; var fov: Float = 0, lens: Float = 0, expo: Float = 0, zref: Float = 0, haze: Float = 0, pad: Float = 0 }
func die(_ s: String) -> Never { FileHandle.standardError.write((s + "\n").data(using: .utf8)!); exit(1) }
func log(_ s: String) { FileHandle.standardError.write((s + "\n").data(using: .utf8)!) }
let job = try JSONDecoder().decode(Job.self, from: Data(contentsOf: URL(fileURLWithPath: CommandLine.arguments[1])))
let dev = MTLCreateSystemDefaultDevice()!, queue = dev.makeCommandQueue()!
var lib: MTLLibrary
do { let src = "#include <metal_stdlib>\nusing namespace metal;\n" + (try String(contentsOfFile: job.code + "/street.metal")) + "\n" + (try String(contentsOfFile: job.code + "/trace.metal")); let o = MTLCompileOptions(); o.fastMathEnabled = true; lib = try dev.makeLibrary(source: src, options: o) } catch { die("compile: \(error)") }
func pipe(_ n: String) -> MTLComputePipelineState { do { return try dev.makeComputePipelineState(function: lib.makeFunction(name: n)!) } catch { die("\(n): \(error)") } }
let pBake = pipe("bake"), pMax0 = pipe("max0"), pMaxN = pipe("maxn"), pZ = pipe("zmax"), pTrace = pipe("trace"), pDev = pipe("develop")
func run(_ f: (MTLComputeCommandEncoder) -> Void) { let c = queue.makeCommandBuffer()!, e = c.makeComputeCommandEncoder()!; f(e); e.endEncoding(); c.commit(); c.waitUntilCompleted(); if let er = c.error { die("gpu: \(er)") } }
func tex(_ f: MTLPixelFormat, _ n: Int, _ mips: Int = 1) -> MTLTexture { let d = MTLTextureDescriptor.texture2DDescriptor(pixelFormat: f, width: n, height: n, mipmapped: mips > 1); d.mipmapLevelCount = mips; d.usage = [.shaderRead, .shaderWrite, .pixelFormatView]; d.storageMode = .shared; return dev.makeTexture(descriptor: d)! }
let G8 = MTLSize(width: 8, height: 8, depth: 1)
final class Map { var s = Slice(), H: MTLTexture, M: MTLTexture, C: MTLTexture, N: MTLTexture, k = -99
  init(_ n: Int, _ cf: MTLPixelFormat, _ nf: MTLPixelFormat) { s.n = Int32(n); let mips = Int(log2(Double(n))) - 2; s.top = Int32(mips - 1); H = tex(.r32Float, n); M = tex(.r32Float, n, mips); C = tex(cf, n); N = tex(nf, n) }
  func pyramid() { let n = Int(s.n); func v(_ m: Int) -> MTLTexture { M.makeTextureView(pixelFormat: .r32Float, textureType: .type2D, levels: m..<(m + 1), slices: 0..<1)! }
    run { e in e.setComputePipelineState(pMax0); e.setTexture(self.H, index: 0); e.setTexture(v(0), index: 1); e.setBytes(&self.s, length: MemoryLayout<Slice>.stride, index: 0); e.dispatchThreads(MTLSize(width: n, height: n, depth: 1), threadsPerThreadgroup: G8) }
    for m in 1...Int(s.top) { run { e in e.setComputePipelineState(pMaxN); e.setTexture(v(m - 1), index: 0); e.setTexture(v(m), index: 1); e.dispatchThreads(MTLSize(width: n >> m, height: n >> m, depth: 1), threadsPerThreadgroup: G8) } }
    let w = n >> Int(s.top), b = dev.makeBuffer(length: w * w * 4, options: .storageModeShared)!; run { e in e.setComputePipelineState(pZ); e.setTexture(v(Int(self.s.top)), index: 0); e.setBuffer(b, offset: 0, index: 0); e.dispatchThreads(MTLSize(width: w, height: w, depth: 1), threadsPerThreadgroup: MTLSize(width: 4, height: 4, depth: 1)) }
    s.zmax = (0..<(w * w)).map { b.contents().load(fromByteOffset: $0 * 4, as: Float.self) }.max()! + 0.001 } }
// ---- the scan: six sizes of the same tile, as files written by scan_maps.py ----
var scan: [Map] = []
for m in 0..<6 { let n = 4096 >> m, mp = Map(n, .rgba8Unorm, .rg8Unorm); mp.s.tx = 2000 / Float(n); mp.s.ox = -766.8 + mp.s.tx * 0.5; mp.s.oy = -1597.8 + mp.s.tx * 0.5; mp.s.wrap = 1
  func load(_ t: MTLTexture, _ f: String, _ bpp: Int) { let d = try! Data(contentsOf: URL(fileURLWithPath: "\(job.scan)/\(f)\(m).bin"), options: .mappedIfSafe); d.withUnsafeBytes { t.replace(region: MTLRegionMake2D(0, 0, n, n), mipmapLevel: 0, withBytes: $0.baseAddress!, bytesPerRow: n * bpp) } }
  load(mp.H, "h", 4); load(mp.C, "c", 4); load(mp.N, "n", 2); mp.pyramid(); scan.append(mp) }
// ---- the code: a stack of maps around the dive spot, each twice as wide as the last ----
let R = job.size ?? 4096, S0: Float = 24
var pool: [Map] = (0..<4).map { _ in Map(R, .rgba8Unorm, .r16Float) }
var bakeSec = 0.0, baked = 0
func code(_ k: Int, keep: Set<Int>) -> Map { if let m = pool.first(where: { $0.k == k }) { return m }; let m = pool.first { !keep.contains($0.k) }!; m.k = k; let t0 = Date(); m.s.tx = S0 * pow(2, Float(k)) / Float(R); m.s.ox = -m.s.tx * Float(R) / 2; m.s.oy = m.s.ox; m.s.wrap = 0
  let st = 512; for y in stride(from: 0, to: R, by: st) { for x in stride(from: 0, to: R, by: st) { run { e in e.setComputePipelineState(pBake); e.setTexture(m.H, index: 0); e.setTexture(m.C, index: 1); e.setTexture(m.N, index: 2); e.setBytes(&m.s, length: MemoryLayout<Slice>.stride, index: 0); var o = SIMD2<UInt32>(UInt32(x), UInt32(y)); e.setBytes(&o, length: 8, index: 1); e.dispatchThreads(MTLSize(width: st, height: st, depth: 1), threadsPerThreadgroup: G8) } } }
  m.pyramid(); bakeSec += Date().timeIntervalSince(t0); baked += 1; return m }
let W = job.W, H = job.H, acc = dev.makeBuffer(length: W * H * 16, options: .storageModeShared)!, out = dev.makeBuffer(length: W * H * 6, options: .storageModeShared)!
let raw: FileHandle? = job.raw.map { p in if p == "-" { return FileHandle.standardOutput }; FileManager.default.createFile(atPath: p, contents: nil); return FileHandle(forWritingAtPath: p)! }
let t00 = Date()
// how far from the dive spot the corners of the picture see the ground; the biggest map has to reach that far or the street ends in mid-view
func reach(_ c: [Float], _ px: Float, _ py: Float) -> Float { let th = tan(job.fov / 2), w = pow(2, c[0]), D = w * 0.5 / th, cy = cos(c[1]), sy = sin(c[1]), cp = cos(c[2]), sp = sin(c[2]); let fw = SIMD3<Float>(sy * cp, cy * cp, -sp), rt = SIMD3<Float>(cy, -sy, 0), up = simd_cross(rt, fw), o = SIMD3<Float>(px, -py, c[3]) - fw * D; var m: Float = 0
  for x in [-th, th] { for y in [-th, th] { let d = fw + rt * x + up * (y * Float(H) / Float(W)); if d.z > -1e-3 { return .infinity }; let q = o + d * ((c[3] - o.z) / d.z); m = max(m, abs(q.x), abs(q.y)) } }; return m }
for (fi, f) in job.frames.enumerated() {
  let w = pow(2, min(f.a[0], f.b[0])); let need = log2(2.0 * w / S0); var k0 = max(0, Int(floor(need))); let see = max(reach(f.a, f.pan[0], f.pan[1]), reach(f.b, f.pan[2], f.pan[3])); let near = k0; while S0 * pow(2, Float(k0 + 3)) / 2 * 0.94 < see && k0 < near + 2 { k0 += 1 }; let ks = [k0, k0 + 1, k0 + 2, k0 + 3]
  let maps = ks.map { code($0, keep: Set(ks)) } + scan; var L = maps.map { $0.s }
  var F = Frame(); F.a = SIMD4(f.a[0], f.a[1], f.a[2], f.a[3]); F.b = SIMD4(f.b[0], f.b[1], f.b[2], f.b[3]); F.pan = SIMD4(f.pan[0], f.pan[1], f.pan[2], f.pan[3]); let sn = simd_normalize(SIMD3(job.sun[0], job.sun[1], job.sun[2])); F.sun = SIMD4(sn, job.sun[3]); F.sunC = SIMD4(job.sunC[0], job.sunC[1], job.sunC[2], 0); F.sky0 = SIMD4(job.sky0[0], job.sky0[1], job.sky0[2], 0); F.sky1 = SIMD4(job.sky1[0], job.sky1[1], job.sky1[2], 0)
  F.slider = SIMD2(f.slider[0], f.slider[1]); F.res = SIMD2(Float(W), Float(H)); F.nCode = 4; F.mode = Int32(f.mode ?? 0); F.fov = job.fov; F.lens = job.lens; F.expo = f.expo ?? job.expo; F.haze = job.haze
  memset(acc.contents(), 0, W * H * 16); let T = 320, chunk = 8; let t0 = Date()
  for s in stride(from: 0, to: job.spp, by: chunk) { for y in stride(from: 0, to: H, by: T) { for x in stride(from: 0, to: W, by: T) { F.off = SIMD2(UInt32(x), UInt32(y)); F.s0 = UInt32(s); F.ns = UInt32(min(chunk, job.spp - s))
    run { e in e.setComputePipelineState(pTrace); for (i, m) in maps.enumerated() { e.setTexture(m.H, index: i); e.setTexture(m.M, index: 10 + i); e.setTexture(m.C, index: 20 + i); e.setTexture(m.N, index: 30 + i) }; e.setBuffer(acc, offset: 0, index: 0); e.setBytes(&F, length: MemoryLayout<Frame>.stride, index: 1); e.setBytes(&L, length: MemoryLayout<Slice>.stride * L.count, index: 2); e.dispatchThreads(MTLSize(width: T, height: T, depth: 1), threadsPerThreadgroup: G8) } } } }
  run { e in e.setComputePipelineState(pDev); e.setBuffer(acc, offset: 0, index: 0); e.setBuffer(out, offset: 0, index: 1); e.setBytes(&F, length: MemoryLayout<Frame>.stride, index: 2); e.dispatchThreads(MTLSize(width: W, height: H, depth: 1), threadsPerThreadgroup: G8) }
  if k0 != near { log("frame \(fi): one size up, the view reaches \(Int(see)) mm") }
  if fi < 6 || fi % 30 == 0 { log(String(format: "frame %d  width %.1f mm  maps %d..  trace %.2fs  (baked %d maps in %.1fs)  total %.0fs", fi, w, k0, Date().timeIntervalSince(t0), baked, bakeSec, Date().timeIntervalSince(t00))) }
  if let p = f.png { let d = Data(bytes: out.contents(), count: W * H * 6), img = CGImage(width: W, height: H, bitsPerComponent: 16, bitsPerPixel: 48, bytesPerRow: W * 6, space: CGColorSpace(name: CGColorSpace.sRGB)!, bitmapInfo: CGBitmapInfo(rawValue: CGImageAlphaInfo.none.rawValue | CGBitmapInfo.byteOrder16Little.rawValue), provider: CGDataProvider(data: d as CFData)!, decode: nil, shouldInterpolate: false, intent: .defaultIntent)!; let dst = CGImageDestinationCreateWithURL(URL(fileURLWithPath: p) as CFURL, "public.png" as CFString, 1, nil)!; CGImageDestinationAddImage(dst, img, nil); CGImageDestinationFinalize(dst) }
  if let r = raw { r.write(Data(bytesNoCopy: out.contents(), count: W * H * 6, deallocator: .none)) }
}
